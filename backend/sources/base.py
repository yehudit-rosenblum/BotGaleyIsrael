"""
ממשק בסיס למקור מידע (מבזקים.נט).
"""

from abc import ABC, abstractmethod


class BaseSource(ABC):
    """מקור מידע אחד – מבזקים.נט."""

    @property
    @abstractmethod
    def name(self) -> str:
        """שם המקור (למשל: mivzakim)."""
        ...

    @abstractmethod
    def fetch(self, max_items: int = 80) -> str:
        """
        שואב תוכן גולמי מהמקור.
        מחזיר טקסט מעוצב להזנה ל-Gemini (שורות: זמן | כותרת או דומה).
        """
        ...
