@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>nul
if %errorlevel% equ 0 (
  py -3 -B app.py
) else (
  python -B app.py
)
if errorlevel 1 (
  echo Could not start the lab. Install Python 3.15 with Tkinter.
  pause
)
