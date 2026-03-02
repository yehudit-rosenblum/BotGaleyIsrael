# Newsbot Galey Israel

**עורך מהדורות חדשות חכם** לרדיו גלי ישראל – המרת מבזקים גולמיים למהדורה מוכנה לשידור.

---

## התחלה מהירה

### 1. התקנה

```bash
cd newsbot
python -m pip install -r requirements.txt
```

### 2. הגדרת מפתח API

צור קובץ `.env` בתיקיית הפרויקט והוסף:

```
GEMINI_API_KEY=your_api_key_here
```

מפתח ניתן לקבל ב-[Google AI Studio](https://aistudio.google.com/apikey).

### 3. הרצה

**חשוב:** להריץ מתוך תיקיית הפרויקט (newsbot), כדי שכל ה-routes ייטענו.

```bash
cd newsbot
python -m uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

או הרצת הקובץ `run_server.bat`.

אם מתקבלת שגיאה 404 בלחיצה על "צור מהדורה" – עצור את השרת והפעל מחדש.

### 4. שימוש

פתח בדפדפן: **http://localhost:8000**

1. לחץ על "צור מהדורה" (התוכן נשאב אוטומטית ממבזקים.נט)  
2. העתק את המהדורה המוכנה לוורד  

---

## מה המערכת עושה

- **מעבד** מבזקי חדשות גולמיים לפי כללי עריכה מקצועיים  
- **מיישם** את חמשת המ"מים, טרמינולוגיה ימנית וסינון ידיעות  
- **מוסיף** ניקוד לשמות לועזיים ומילים מאתגרות  
- **משווה** למהדורה קודמת ומפחית חזרתיות  

---

## קישורים שימושיים

| קישור | תיאור |
|-------|-------|
| [http://localhost:8000](http://localhost:8000) | ממשק המשתמש |
| [http://localhost:8000/docs](http://localhost:8000/docs) | תיעוד API (Swagger) |
| [http://localhost:8000/redoc](http://localhost:8000/redoc) | תיעוד API (ReDoc) |

---

## מקורות מידע

המערכת שואבת תוכן **אוטומטית** – המשתמש לא בוחר מקור.

- **מבזקים.נט** – המקור היחיד.

## מבנה הפרויקט

```
newsbot/
├── backend/
│   ├── main.py             # FastAPI – נקודת כניסה
│   ├── gemini_service.py   # שירות Gemini
│   ├── guidelines.py       # הנחיות למהדורה (Guidelines)
│   ├── models.py           # מודלים
│   ├── sources/            # שואב ממבזקים.נט
│   │   ├── base.py         # ממשק מקור
│   │   ├── aggregator.py   # שליפת תוכן ממבזקים.נט
│   │   └── mivzakim_source.py
│   ├── mivzakim_scraper.py
│   └── Front/
│       └── index.html
├── requirements.txt
├── .env.example
├── run_server.bat
└── README.md
```
