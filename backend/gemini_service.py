"""
שירות לעיבוד מבזקים למהדורת חדשות.
ניסיון ראשון עם Gemini; אם ה-API נכשל – גיבוי: בניית הרשימה בפייתון.
"""

import os
import re
import google.generativeai as genai
from backend.guidelines import SYSTEM_PROMPT

# מזהה URL בשורה – קודם כל מחפשים קישור, אחר כך כותרת
_URL_IN_LINE = re.compile(r"(https?://[^\s\]>\"]+)", re.ASCII)


def _format_edition_from_raw(raw_text: str, max_lines: int = 20) -> str:
    """
    בונה 20 שורות מהנתונים הגולמיים. כל שורה: מספר. כותרת. URL
    "כשל" מופיע רק כשאין קישור תקין בשורה (לא ליד כל כותרת).
    """
    all_lines = [ln.strip() for ln in raw_text.strip().split("\n") if ln.strip()]
    lines = [ln for ln in all_lines if not ln.startswith("[מקור:")][:max_lines]
    out: list[str] = []
    for i, line in enumerate(lines, start=1):
        url = ""
        title = ""
        # קודם: חילוץ URL עם regex – כך נקבל קישור גם אם המפריד שונה
        match = _URL_IN_LINE.search(line)
        if match:
            url = match.group(1).rstrip(".,;:)")
            before_url = line[: match.start()].strip()
            # כותרת = מה שיש לפני ה-URL (בדרך כלל אחרי המפריד השני)
            for sep in (" | ", "|"):
                if sep in before_url:
                    parts = before_url.split(sep)
                    if len(parts) >= 2:
                        title = parts[-1].strip()
                    else:
                        title = before_url.strip()
                    break
            else:
                title = before_url or "—"
        else:
            # אין קישור – ננסה לפרק לפי | כדי לקבל כותרת
            parts = [p.strip() for p in line.split(" | ", 2)]
            if len(parts) == 1:
                parts = [p.strip() for p in line.split("|", 2)]
            if len(parts) >= 2:
                title = parts[1]
        if url:
            out.append(f"{i}. {title} {url}")
        else:
            # בלי קישור – רק המילה כשל, בלי כותרת
            out.append(f"{i}. כשל")
    return "\n".join(out)


def init_gemini() -> None:
    """אתחול Gemini API עם מפתח מהסביבה."""
    api_key = (os.getenv("GEMINI_API_KEY") or "").strip()
    if not api_key:
        raise ValueError("GEMINI_API_KEY לא הוגדר. הגדר את המשתנה בקובץ .env")
    genai.configure(api_key=api_key)


def create_edition(raw_text: str, edition_hour: int = 0) -> str:
    """
    יוצר מהדורת חדשות מטקסט גולמי – קודם עם Gemini, אם נכשל עם פורמט בפייתון.
    """
    init_gemini()
    model = genai.GenerativeModel(
        model_name="gemini-1.5-flash",
        system_instruction=SYSTEM_PROMPT,
        generation_config={
            "temperature": 0.1,
            "top_p": 0.95,
            "top_k": 40,
            "max_output_tokens": 8192,
        },
    )
    user_content = f"""הנה הנתונים (כל שורה: שעה | כותרת | URL):

---
{raw_text}
---

הפוך ל-20 שורות. כל פריט בשורה אחת: מספר. כותרת. URL
העתק את ה-URL תו-בתו מהנתונים. אסור להמציא קישור. אם אין URL – כתוב רק: מספר. כשל
ללא הקדמה וללא סיום."""

    try:
        response = model.generate_content(user_content)
        return (response.text or "").strip()
    except Exception as e:
        err = str(e).lower()
        if "api key" in err or "api_key" in err or "invalid" in err and "key" in err:
            raise ValueError(
                "מפתח Gemini API לא תקין. בדוק GEMINI_API_KEY ב-.env (מ-aistudio.google.com/apikey)"
            ) from e
        # גיבוי: רשימה בפייתון אם Gemini נכשל (מכסה, רשת וכו')
        return _format_edition_from_raw(raw_text, max_lines=20)
