@echo off
echo ========================================
echo Cog Speak Installer
echo ========================================
echo.

cd /d "%~dp0"

echo Creating virtual environment...
python -m venv venv
if errorlevel 1 (
    echo Error: Python not found. Please install Python 3.10+
    pause
    exit /b 1
)

echo.
echo Activating virtual environment...
call venv\Scripts\activate

echo.
echo Installing dependencies...
pip install -r requirements.txt
if errorlevel 1 (
    echo Error installing dependencies
    pause
    exit /b 1
)

echo.
echo ========================================
echo Installation complete!
echo ========================================
echo.
echo To run Cog Speak:
echo   1. Double-click run.bat
echo   OR
echo   2. Open terminal and run:
echo      .\venv\Scripts\activate
echo      python src\app.py
echo.
echo First run will download the Whisper model (~150MB).
echo.
pause
