"""Offline snapshot of actual CBBO date arrays (2026 onwards), not recurrences."""
from __future__ import annotations

import json
from datetime import date
from pathlib import Path

from .schedule import Collection, group_events, official_events

SNAPSHOT_DATE = date(2026, 12, 24)


def build(municipality: str, zone: str = "default") -> list[Collection]:
    """Load exact published dates, including holiday shifts and available 2027 dates."""
    payload = json.loads(Path(__file__).with_name("official_calendar.json").read_text(encoding="utf-8"))
    arrays = payload["municipalities"].get(municipality, {})
    return group_events(official_events(arrays), municipality, zone)
