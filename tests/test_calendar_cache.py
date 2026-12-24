"""Coordinator fallback regression tests with minimal Home Assistant stubs."""
import asyncio
import importlib
import sys
import types
from datetime import datetime, timezone
from unittest.mock import AsyncMock
from pathlib import Path

import pytest


@pytest.fixture
def coordinator(monkeypatch):
    pkg = types.ModuleType("cbbo_cache_test")
    pkg.__path__ = [str(Path(__file__).resolve().parents[1] / "custom_components" / "cbbo_waste_collection")]
    monkeypatch.setitem(sys.modules, pkg.__name__, pkg)
    class Generic:
        def __class_getitem__(cls, key):
            return cls
    class UpdateFailed(Exception):
        pass
    class Store(Generic):
        pass
    modules = {
        "homeassistant": {},
        "homeassistant.config_entries": {"ConfigEntry": object},
        "homeassistant.core": {"HomeAssistant": object},
        "homeassistant.helpers": {},
        "homeassistant.helpers.aiohttp_client": {"async_get_clientsession": lambda hass: None},
        "homeassistant.helpers.storage": {"Store": Store},
        "homeassistant.helpers.update_coordinator": {"DataUpdateCoordinator": Generic, "UpdateFailed": UpdateFailed},
        "homeassistant.util": {"dt": types.SimpleNamespace(now=lambda: datetime(2026, 12, 24),
                                                          utcnow=lambda: datetime(2026, 12, 24, tzinfo=timezone.utc))},
    }
    for name, attrs in modules.items():
        mod = types.ModuleType(name)
        mod.__dict__.update(attrs)
        monkeypatch.setitem(sys.modules, name, mod)
    module = importlib.import_module(pkg.__name__ + ".coordinator")
    c = object.__new__(module.CBBOWasteCoordinator)
    c.municipality, c.zone = "mazzano", "south"
    c._collections, c._data_source = [], None
    c._store = types.SimpleNamespace(async_load=AsyncMock(), async_save=AsyncMock())
    async def executor(fn, *args):
        return fn(*args)
    c.hass = types.SimpleNamespace(async_add_executor_job=executor)
    yield c, module
    for name in list(sys.modules):
        if name.startswith(pkg.__name__ + "."):
            sys.modules.pop(name)


def test_old_cache_ignored_and_fallback_stays_fallback(coordinator):
    c, mod = coordinator
    c._store.async_load.return_value = {"collections": [
        {"day": "2026-12-25", "waste_types": ["paper"], "labels": ["Carta e cartone"]}
    ]}
    err = mod.CBBOApiError("offline")
    assert asyncio.run(c._load_fallback(err)) == (False, "bundled_mazzano_2026")
    assert not any(x.day.isoformat() == "2026-12-25" for x in c._collections)
    assert asyncio.run(c._load_fallback(err)) == (False, "bundled_mazzano_2026")


def test_valid_cache_and_zone_isolation(coordinator):
    c, mod = coordinator
    data = mod.build_bundled_2026("mazzano", "south")
    c._store.async_load.return_value = {"format": "cbbo-date-arrays-v1", "municipality": "mazzano",
        "zone": "south", "collections": [c._serialize(x) for x in data]}
    assert asyncio.run(c._load_fallback(mod.CBBOApiError("offline"))) == (True, "cache")
    c._store.async_load.return_value["zone"] = "north"
    c._collections, c._data_source = [], None
    assert asyncio.run(c._load_fallback(mod.CBBOApiError("offline"))) == (False, "bundled_mazzano_2026")


def test_expired_cache_and_snapshot_are_not_used(coordinator, monkeypatch):
    c, mod = coordinator
    c._store.async_load.return_value = None
    monkeypatch.setattr(mod.dt_util, "now", lambda: datetime(2029, 1, 1))
    with pytest.raises(mod.UpdateFailed):
        asyncio.run(c._load_fallback(mod.CBBOApiError("offline")))
