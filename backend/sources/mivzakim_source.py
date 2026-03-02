"""
מקור: אתר מבזקים.נט
"""

from backend.sources.base import BaseSource
from backend.mivzakim_scraper import fetch_raw_flashes


class MivzakimSource(BaseSource):
    @property
    def name(self) -> str:
        return "mivzakim"

    def fetch(self, max_items: int = 80) -> str:
        return fetch_raw_flashes(max_items=max_items)
