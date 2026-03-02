"""
מודלים ל-API
"""

from pydantic import BaseModel, Field


class CreateEditionRequest(BaseModel):
    """בקשת יצירת מהדורה"""

    raw_text: str = Field(..., description="מבזקים גולמיים או טקסט מהאתר")


class CreateEditionFromMivzakimRequest(BaseModel):
    """בקשת יצירת מהדורה ממבזקים (מקור קבוע: mivzakim.net)"""
    pass


class CreateEditionResponse(BaseModel):
    """תשובת מהדורה"""

    edition: str = Field(..., description="המהדורה המעובדת")
    success: bool = Field(True, description="האם העיבוד הצליח")
