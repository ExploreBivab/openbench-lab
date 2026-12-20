@echo off
cd /d "%~dp0"
where python >nul 2>nul
if errorlevel 1 (
  echo Python 3.10+ is required. Install it from python.org and enable Add Python to PATH.
  pause
  exit /b 1
)
echo Open http://127.0.0.1:8765 after the server starts.
python -m openbench serve
pause
