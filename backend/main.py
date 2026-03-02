"""
Newsbot Galey Israel - API שרת
"""

from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

from fastapi import Body, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from backend.models import (
    CreateEditionFromMivzakimRequest,
    CreateEditionRequest,
    CreateEditionResponse,
)
from backend.gemini_service import create_edition
from backend.mivzakim_scraper import fetch_raw_flashes

BASE_DIR = Path(__file__).resolve().parent

app = FastAPI(
    title="Newsbot Galey Israel",
    description="כלי אוטומטי ליצירת מהדורות חדשות לרדיו גלי ישראל – מבזקים גולמיים למהדורה מוכנה לשידור.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS - לאפשר חיבור מ-Angular
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:4200", "http://127.0.0.1:4200"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Front – ממשק המשתמש
app.mount("/Front", StaticFiles(directory=BASE_DIR / "Front"), name="Front")


@app.get("/")
def root():
    """דף הבית – ממשק יצירת המהדורה"""
    return FileResponse(BASE_DIR / "Front" / "index.html")


@app.get("/api/health")
def health():
    """בדיקת תקינות השרת"""
    return {"status": "ok", "message": "Newsbot Galey Israel"}


def _edition_hour() -> int:
    """שעת המהדורה = השעה העגולה הבאה (למשל 8:05 → 9)."""
    from datetime import datetime
    return (datetime.now().hour + 1) % 24


def _create_edition_from_sources() -> CreateEditionResponse:
    """שואב ישירות ממבזקים.נט (RSS/HTML) ויוצר 20 שורות עם קישורים אמיתיים."""
    raw_text = fetch_raw_flashes(max_items=80)
    edition_hour = _edition_hour()
    edition = create_edition(raw_text=raw_text, edition_hour=edition_hour)
    return CreateEditionResponse(edition=edition, success=True)


# כותרות נגד מטמון – כל לחיצה תקבל נתונים עדכניים מה-RSS
_NO_CACHE_HEADERS = {
    "Cache-Control": "no-store, no-cache, must-revalidate, max-age=0",
    "Pragma": "no-cache",
}


@app.post("/api/create-edition", response_model=CreateEditionResponse)
def create_edition_endpoint(
    request: CreateEditionFromMivzakimRequest = Body(default=CreateEditionFromMivzakimRequest()),
):
    """יוצר מהדורת חדשות – התוכן נשאב אוטומטית ממבזקים.נט (ללא מטמון)."""
    try:
        data = _create_edition_from_sources()
        return JSONResponse(
            content=data.model_dump(),
            headers=_NO_CACHE_HEADERS,
        )
    except ValueError as e:
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        msg = str(e)
        if "API key" in msg or "API_KEY" in msg:
            msg = "מפתח Gemini API לא תקין או חסר. עדכני את GEMINI_API_KEY ב-.env (מ-aistudio.google.com/apikey)"
        raise HTTPException(status_code=500, detail=msg)


# תאימות לאחור – אותו שירות
@app.post("/api/edition-from-mivzakim", response_model=CreateEditionResponse)
def create_edition_from_mivzakim(
    request: CreateEditionFromMivzakimRequest = Body(default=CreateEditionFromMivzakimRequest()),
):
    """אותו שירות כמו create-edition (תאימות לאחור)."""
    try:
        data = _create_edition_from_sources()
        return JSONResponse(content=data.model_dump(), headers=_NO_CACHE_HEADERS)
    except ValueError as e:
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        msg = str(e)
        if "API key" in msg or "API_KEY" in msg:
            msg = "מפתח Gemini API לא תקין או חסר. עדכני את GEMINI_API_KEY ב-.env (מ-aistudio.google.com/apikey)"
        raise HTTPException(status_code=500, detail=msg)


@app.post("/api/edition", response_model=CreateEditionResponse)
def create_news_edition(request: CreateEditionRequest):
    """
    יוצר מהדורת חדשות מטקסט גולמי (לשימוש API בלבד).

    - **raw_text**: מבזקי חדשות גולמיים (חובה)
    """
    try:
        edition_hour = _edition_hour()
        edition = create_edition(
            raw_text=request.raw_text,
            edition_hour=edition_hour,
        )
        return CreateEditionResponse(edition=edition, success=True)
    except ValueError as e:
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"שגיאה בעיבוד: {str(e)}")
