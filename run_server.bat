@echo off
cd /d "%~dp0"
echo Newsbot Galey Israel - Starting server...
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
pause
