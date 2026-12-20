@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (
  python -m workspace_ui
) else (
  py -3 -m workspace_ui
)
if errorlevel 1 pause
