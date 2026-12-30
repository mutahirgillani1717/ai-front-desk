@echo off
cd /d "%~dp0"
"%USERPROFILE%\ai-env\Scripts\python.exe" -m uvicorn main:app --reload
pause
