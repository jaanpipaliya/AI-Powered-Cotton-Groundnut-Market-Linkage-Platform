@echo off
title KisanMitra AI - Starting...
color 0A

echo.
echo  ===================================================
echo   KISANMITRA AI - Cotton ^& Groundnut Intelligence
echo  ===================================================
echo.
echo  Starting server on http://localhost:5000
echo.

:: Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo  [ERROR] Python not found. Please install Python 3.9+
    echo  Download from: https://www.python.org/downloads/
    pause
    exit /b 1
)

:: Install dependencies silently if missing
echo  Checking dependencies...
python -m pip install flask flask-cors python-dotenv requests --quiet --disable-pip-version-check 2>nul
echo  Dependencies OK.
echo.

:: Create .env if missing
if not exist "%~dp0.env" (
    echo  Creating .env from .env.example...
    copy "%~dp0.env.example" "%~dp0.env" >nul
    echo  [!] Please edit .env and add your GROQ_API_KEY
)

:: Start server in background-ish and open browser after delay
echo  Launching server...
cd /d "%~dp0server"

:: Open browser after 3 seconds (in background)
start "" cmd /c "timeout /t 3 /nobreak >nul && start http://localhost:5000"

:: Start the Flask server (foreground - Ctrl+C to stop)
python app.py

echo.
echo  Server stopped. Press any key to exit.
pause >nul
