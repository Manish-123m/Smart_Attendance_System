@echo off
echo ========================================
echo   SmartAttend - Setup Script (Windows)
echo ========================================

echo [1/4] Creating virtual environment...
python -m venv venv

echo [2/4] Activating virtual environment...
call venv\Scripts\activate

echo [3/4] Installing dependencies...
pip install -r requirements.txt

echo [4/4] Starting application...
python app.py

pause
