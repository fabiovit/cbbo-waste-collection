"""Collection models and waste-title normalization."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
import re
from typing import Final

ORGANIC: Final = "organic"
PLASTIC: Final = "plastic"
PAPER: Final = "paper"
GLASS_CANS: Final = "glass_cans"
RESIDUAL: Final = "residual"
SANITARY: Final = "sanitary"
GREEN: Final = "green"
OTHER: Final = "other"

LABELS: Final[dict[str, str]] = {
    ORGANIC: "Frazione organica",
    PLASTIC: "Imballaggi in plastica",
    PAPER: "Carta e cartone",
    GLASS_CANS: "Vetro e lattine",
    RESIDUAL: "Rifiuti non differenziabili",
    SANITARY: "Tessili sanitari",
    GREEN: "Verde",
    OTHER: "Altro",
}

ICONS: Final[dict[str, str]] = {
    ORGANIC: "mdi:food-apple",
    PLASTIC: "mdi:bottle-soda",
    PAPER: "mdi:package-variant",
    GLASS_CANS: "mdi:bottle-wine",
    RESIDUAL: "mdi:trash-can",
    SANITARY: "mdi:baby-face-outline",
    GREEN: "mdi:leaf",
    OTHER: "mdi:recycle",
}

PATTERNS: Final[tuple[tuple[str, str], ...]] = (
    (r"frazione organica|\borganico\b|umido", ORGANIC),
    (r"imballaggi? in plastica|\bplastica\b", PLASTIC),
    (r"carta e cartone|\bcarta\b|cartone", PAPER),
    (r"vetro e lattine|vetro.*lattine|\bvetro\b|lattine", GLASS_CANS),
    (
        r"rifiut[oi] non differenziabil|rifiut[oi] non riciclabil|"
        r"indifferenziat|secco residuo",
        RESIDUAL,
    ),
    (r"tessili sanitari|pannolini|pannoloni", SANITARY),
    (r"sfalci e ramaglie|\bverde\b", GREEN),
)


@dataclass(frozen=True, slots=True)
class Collection:
    """One collection date and all waste types collected on that date."""

    day: date
    waste_types: tuple[str, ...]
    labels: tuple[str, ...]


def normalize_title(title: str) -> tuple[str, str]:
    """Normalize a CBBO event title to a stable waste type and label."""
    clean = " ".join(
        re.sub(r"<[^>]+>", " ", title).replace("&amp;", "&").split()
    ).strip(" -–—")
    lowered = clean.casefold()

    for pattern, waste_type in PATTERNS:
        if re.search(pattern, lowered):
            return waste_type, LABELS[waste_type]

    return OTHER, clean or LABELS[OTHER]


# Names used by CBBO's calendario-comuni.js. Collection-center closures,
# Ecocar and bulky-waste appointments are not regular door-to-door pickups.
OFFICIAL_ARRAYS: Final = {
    "carta": (PAPER, None),
    "organico": (ORGANIC, None),
    "plastica": (PLASTIC, None),
    "solidi_urbani": (RESIDUAL, None),
    "solidi_urbani_nord": (RESIDUAL, "north"),
    "solidi_urbani_sud": (RESIDUAL, "south"),
    "tessili": (SANITARY, None),
    "verde": (GREEN, None),
    "vetro_e_lattine": (GLASS_CANS, None),
}


def official_events(arrays: dict[str, list[str]]) -> list[tuple[date, str, str | None]]:
    """Convert exact date arrays to normalized events, ignoring malformed dates."""
    events = set()
    for name, dates in arrays.items():
        if name not in OFFICIAL_ARRAYS:
            continue
        kind, zone = OFFICIAL_ARRAYS[name]
        for value in dates:
            try:
                day = date.fromisoformat(value)
            except ValueError:
                continue
            if day.year >= 2020:
                events.add((day, LABELS[kind], zone))
    return sorted(events, key=lambda event: (event[0], event[1], event[2] or ""))


def group_events(events, municipality: str, zone: str) -> list[Collection]:
    """Merge same-day waste types without losing the Mazzano zone."""
    grouped: dict[date, dict[str, str]] = {}
    for day, title, event_zone in events:
        if municipality == "mazzano" and zone in ("north", "south"):
            if event_zone and event_zone != zone:
                continue
        kind, label = normalize_title(title)
        if kind != OTHER:
            grouped.setdefault(day, {})[kind] = label
    return [Collection(day, tuple(types), tuple(types.values()))
            for day, types in sorted(grouped.items())]


def covers(collections: list[Collection], today: date) -> bool:
    """Require known dates through tomorrow, not an expired schedule."""
    from datetime import timedelta
    return bool(collections and collections[0].day <= today
                and collections[-1].day >= today + timedelta(days=1))


def filter_collections(collections: list[Collection], include_green: bool,
                       include_sanitary: bool) -> list[Collection]:
    """Filter individual waste types, never the entire day."""
    result = []
    for item in collections:
        pairs = [(kind, label) for kind, label in zip(item.waste_types, item.labels)
                 if (include_green or kind != GREEN) and (include_sanitary or kind != SANITARY)]
        if pairs:
            result.append(Collection(item.day, tuple(x[0] for x in pairs), tuple(x[1] for x in pairs)))
    return result
