"""HTTP client for exact public CBBO calendar date arrays."""
from __future__ import annotations

import html
import re
from collections import defaultdict
from datetime import date
from urllib.parse import urljoin

from aiohttp import ClientError, ClientSession, ClientTimeout

from .const import BASE_URL
from .schedule import Collection, OFFICIAL_ARRAYS, group_events, official_events

# CBBO serves one date_*.push('YYYY-MM-DD') per inline script.
_PUSH = re.compile(r"""\bdate_(\w+)\s*\.\s*push\s*\(\s*(['"])(\d{4}-\d{2}-\d{2})\2\s*\)""")
_SCRIPT = re.compile(r"<script\b[^>]*>(.*?)</script\s*>", re.I | re.S)


class CBBOApiError(Exception):
    """Raised when data cannot be downloaded or parsed."""


def source_url(municipality: str) -> str:
    """Use the actual CBBO slug while keeping existing HA entity IDs."""
    slug = "sanzeno-naviglio" if municipality == "san-zeno-naviglio" else municipality
    return f"{BASE_URL}/{slug}"


class CBBOApiClient:
    def __init__(self, session: ClientSession) -> None:
        self._session = session
        self.last_pdf_url: str | None = None
        self.last_center_closures: list[str] | None = None

    async def async_get_collections(self, municipality: str, zone: str) -> list[Collection]:
        self.last_pdf_url = None
        self.last_center_closures = None
        try:
            async with self._session.get(
                source_url(municipality),
                timeout=ClientTimeout(total=30),
                allow_redirects=True,
                headers={"Accept-Language": "it-IT,it;q=0.9",
                         "User-Agent": "HomeAssistant-CBBO-Waste-Collection/3.0.3"},
            ) as response:
                response.raise_for_status()
                body = await response.text()
        except (ClientError, TimeoutError) as err:
            raise CBBOApiError(f"Download non riuscito: {err}") from err

        self.last_pdf_url = self.discover_ecocalendar_url(body)
        self.last_center_closures = self.parse_center_closures(body)
        result = group_events(self.parse_events(body), municipality, zone)
        if not result:
            raise CBBOApiError("Calendario non riconosciuto nella pagina CBBO")
        return result

    @staticmethod
    def discover_ecocalendar_url(body: str) -> str | None:
        text = html.unescape(body).replace("\\/", "/")
        matches = re.findall(r"""href\s*=\s*["']([^"']+?\.pdf(?:\?[^"']*)?\s*)["']""", text, re.I)
        for value in matches:
            if "ecocalend" in value.casefold():
                return urljoin(BASE_URL + "/", value.strip())
        return None

    @staticmethod
    def parse_events(body: str) -> list[tuple[date, str, str | None]]:
        """Read only official dates, never infer them from page prose or weekdays."""
        arrays: dict[str, list[str]] = defaultdict(list)
        for script in _SCRIPT.findall(body):
            for name, _, day in _PUSH.findall(script):
                if name in OFFICIAL_ARRAYS:
                    arrays[name].append(day)
        return official_events(arrays)


    @staticmethod
    def parse_center_closures(body: str) -> list[str] | None:
        """Read official center closure dates separately from waste pickups."""
        dates = set()
        for script in _SCRIPT.findall(body):
            for name, _, value in _PUSH.findall(script):
                if name != "chiusura_centro_raccolta":
                    continue
                try:
                    day = date.fromisoformat(value)
                except ValueError:
                    continue
                if day.year >= 2026:
                    dates.add(day.isoformat())
        return sorted(dates) if dates else None
