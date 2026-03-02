"""
שואב ממבזקים.נט ומחזיר טקסט גולמי למהדורה.
"""

from backend.sources.mivzakim_source import MivzakimSource

_ENABLED_SOURCES = [MivzakimSource()]


def fetch_all_raw(max_items_per_source: int = 80) -> str:
    """שואב תוכן ממבזקים.נט ומחזיר טקסט מאוחד להזנה ל-Gemini."""
    parts: list[str] = []
    for source in _ENABLED_SOURCES:
        try:
            raw = source.fetch(max_items=max_items_per_source)
            if raw.strip():
                parts.append(f"[מקור: {source.name}]\n{raw}")
        except Exception as e:
            parts.append(f"[מקור: {source.name} – שגיאה: {e}]\n")
    if not parts:
        raise ValueError("לא התקבל תוכן ממבזקים.נט. בדוק את החיבור.")
    return "\n\n".join(parts)
