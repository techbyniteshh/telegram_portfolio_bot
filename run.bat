@echo off
REM run.bat — Windows launcher for Guardian Bot

set "PYTHON_EXE=python"
if exist "%~dp0vir\Scripts\python.exe" set "PYTHON_EXE=%~dp0vir\Scripts\python.exe"

echo Starting Guardian Bot...
"%PYTHON_EXE%" "%~dp0main.py"
pause
