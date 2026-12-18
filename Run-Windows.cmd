@echo off
cd /d "%~dp0"
py -3 reproduce.py
if errorlevel 1 goto done
start "" "runs"
:done
pause
