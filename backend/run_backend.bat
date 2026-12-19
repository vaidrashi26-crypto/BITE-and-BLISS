@echo off
echo ========================================================
echo       BITE ^& BLISS - AI Backend Server Launcher
echo ========================================================
echo.

where python >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Python is not installed or not in your system PATH.
    echo Please install Python 3.10+ from https://www.python.org/downloads/
    echo or run using Docker: docker-compose up --build
    echo.
    pause
    exit /b 1
)

if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
)

echo Activating virtual environment...
call venv\Scripts\activate.bat

echo Installing dependencies from requirements.txt...
pip install -r requirements.txt

echo.
echo Starting BITE ^& BLISS Django Backend at http://localhost:8000
echo Connected to MongoDB (with graceful in-memory fallback)
echo.
python manage.py runserver 0.0.0.0:8000
pause
