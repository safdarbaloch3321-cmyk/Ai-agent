@echo off
setlocal
set "INSTALL_DIR=%LOCALAPPDATA%\Oyy"

echo Installing Oyy in:
echo %INSTALL_DIR%
if not exist "%INSTALL_DIR%" mkdir "%INSTALL_DIR%"

copy /Y "%~dp0main.py" "%INSTALL_DIR%\main.py" >nul
copy /Y "%~dp0requirements.txt" "%INSTALL_DIR%\requirements.txt" >nul

echo.
echo Installing required Python packages...
py -m pip install --upgrade pip
py -m pip install -r "%INSTALL_DIR%\requirements.txt"
if errorlevel 1 (
  echo.
  echo Dependency installation failed. Please send a screenshot of this window.
  pause
  exit /b 1
)

echo.
echo Starting Oyy. It will register itself to start with Windows.
py "%INSTALL_DIR%\main.py"
pause
endlocal
