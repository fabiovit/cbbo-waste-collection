"""Regression tests for the real CBBO date-array schema and offline snapshot."""
import importlib
import json
from datetime import date
from pathlib import Path
import sys
import types

import pytest

ROOT = Path(__file__).resolve().parents[1]
INTEGRATION = ROOT / "custom_components" / "cbbo_waste_collection"
# Import the pure modules without loading Home Assistant itself.
pkg = types.ModuleType("cbbo_calendar_test")
pkg.__path__ = [str(INTEGRATION)]
sys.modules[pkg.__name__] = pkg
api = importlib.import_module(pkg.__name__ + ".api")
schedule = importlib.import_module(pkg.__name__ + ".schedule")
bundled = importlib.import_module(pkg.__name__ + ".bundled_2026")
const = importlib.import_module(pkg.__name__ + ".const")
snapshot = json.loads((INTEGRATION / "official_calendar.json").read_text())["municipalities"]


def day_types(collections, day):
    return next((set(item.waste_types) for item in collections if item.day == day), set())


@pytest.mark.parametrize("zone", ["north", "south"])
def test_mazzano_christmas(zone):
    body = """
    <script>date_organico.push('2026-12-24');</script>
    <script>date_chiusura_centro_raccolta.push('2026-12-25');</script>
    <script>date_chiusura_centro_raccolta.push('2026-12-26');</script>
    <script>date_carta.push('2026-12-26');</script>
    <script>date_tessili.push('2026-12-26');</script>
    """
    for collections in (schedule.group_events(api.CBBOApiClient.parse_events(body), "mazzano", zone),
                        bundled.build("mazzano", zone)):
        assert day_types(collections, date(2026, 12, 25)) == set()
        assert day_types(collections, date(2026, 12, 26)) == {"paper", "sanitary"}
        assert day_types(collections, date(2026, 12, 24)) == {"organic"}


def test_zone_duplicates_and_invalid_dates():
    body = """<script>
    date_solidi_urbani_nord.push('2026-12-23');
    date_solidi_urbani_sud.push("2026-12-30");
    date_carta.push('2026-12-26');
    date_carta.push('2026-12-26');
    date_carta.push('2026-02-30');
    date_solidi_urbani.push('0202-01-22');
    date_ingombranti.push('2026-12-25');
    </script><div>date_carta.push('2026-12-25')</div>"""
    events = api.CBBOApiClient.parse_events(body)
    assert len(events) == 3
    for zone, correct, other in [("north", 23, 30), ("south", 30, 23)]:
        grouped = schedule.group_events(events, "mazzano", zone)
        assert day_types(grouped, date(2026, 12, correct)) == {"residual"}
        assert not day_types(grouped, date(2026, 12, other))


# Independent holiday expectations transcribed from the published arrays
# downloaded on 2026-12-24, not from recurring weekday rules.
CHRISTMAS_26 = {
    "acquafredda": {"organic"},
    "barbariga": {"organic"},
    "calvisano": {"organic", "residual", "sanitary"},
    "capriano-del-colle": {"organic"},
    "carpenedolo": {"organic", "sanitary"},
    "castenedolo": {"residual", "sanitary"},
    "flero": set(),
    "ghedi": {"glass_cans", "sanitary"},
    "isorella": set(),
    "mazzano": {"paper", "sanitary"},
    "montichiari": {"paper"},
    "montirone": set(),
    "nuvolento": {"organic", "plastic"},
    "nuvolera": {"organic", "plastic"},
    "poncarale": {"organic", "paper"},
    "remedello": {"plastic"},
    "san-zeno-naviglio": set(),
    "visano": {"organic"},
}


@pytest.mark.parametrize("municipality", const.MUNICIPALITIES)
def test_all_municipalities(municipality):
    assert set(snapshot) == set(const.MUNICIPALITIES) == set(CHRISTMAS_26)
    zone = "north" if municipality == "mazzano" else "default"
    collections = bundled.build(municipality, zone)
    assert schedule.covers(collections, date(2026, 12, 24))
    assert schedule.covers(collections, date(2027, 1, 6))
    assert day_types(collections, date(2026, 12, 25)) == set()
    assert day_types(collections, date(2026, 12, 26)) == CHRISTMAS_26[municipality]
    # Serialize the official arrays using the real site's script format.
    body = "\n".join(f"<script>date_{name}.push('{day}');</script>"
                     for name, days in snapshot[municipality].items() for day in days)
    assert schedule.group_events(api.CBBOApiClient.parse_events(body), municipality, zone) == collections


def test_expiration_filter_and_slug():
    data = bundled.build("visano")
    assert not schedule.covers(data, date(2027, 3, 1))
    filtered = schedule.filter_collections(bundled.build("mazzano", "south"), True, False)
    assert day_types(filtered, date(2026, 12, 26)) == {"paper"}
    assert api.source_url("san-zeno-naviglio") == "https://www.cbbo.it/sanzeno-naviglio"
    assert api.CBBOApiClient.discover_ecocalendar_url(
        '<a href="  /test/Ecocalendario_2026.pdf\n ">PDF</a>'
    ) == "https://www.cbbo.it/test/Ecocalendario_2026.pdf"


def test_center_closures_distinct_from_waste_pickups():
    body = """<script>
    date_chiusura_centro_raccolta.push('2026-12-25');
    date_chiusura_centro_raccolta.push("2026-12-26");
    date_chiusura_centro_raccolta.push('2026-12-26');
    date_chiusura_centro_raccolta.push('2026-02-30');
    date_carta.push('2026-12-26');
    </script>"""
    assert api.CBBOApiClient.parse_center_closures(body) == ["2026-12-25", "2026-12-26"]
    events = api.CBBOApiClient.parse_events(body)
    assert len(events) == 1
    assert events[0][0] == date(2026, 12, 26)
    assert api.CBBOApiClient.parse_center_closures("<script>date_carta.push('2026-12-26')</script>") is None
