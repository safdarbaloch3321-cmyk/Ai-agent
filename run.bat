@echo off
cd /d "%~dp0"
echo Using default Python launcher...
py --version
py -m pip install --upgrade pip
py -m pip install -r requirements.txt
if errorlevel 1 (
  echo Dependency installation failed. Please send a screenshot of this window.
  pause
  exit /b 1
)
py main.py
pause
