@echo off
cd /d "%~dp0"
echo Using Python 3.11...
py -3.11 --version
if errorlevel 1 (
  echo Python 3.11 was not found. Please check that the Python launcher can find it.
  pause
  exit /b 1
)
py -3.11 -m pip install --upgrade pip
py -3.11 -m pip install -r requirements.txt
if errorlevel 1 (
  echo Dependency installation failed. Please send a screenshot of this window.
  pause
  exit /b 1
)
py -3.11 main.py
pause
