@echo off
echo Starting Cog Speak...
cd /d "%~dp0"
call venv\Scripts\activate
python src\app.py
pause
