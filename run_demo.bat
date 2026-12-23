@echo off
cd /d "%~dp0"
title Fill up or wait

if exist ".venv\Scripts\python.exe" goto ready
set "PY="
py -3 --version >nul 2>&1 && set "PY=py -3"
if not defined PY python --version >nul 2>&1 && set "PY=python"
if not defined PY goto nopython
echo Setting up. The first run takes a few minutes...
%PY% -m venv .venv || goto failed

:ready
.venv\Scripts\python.exe -m pip install --quiet --disable-pip-version-check -r requirements.txt || goto failed
echo.
echo --- Tests ---
.venv\Scripts\python.exe -m pytest -q || goto failed
echo.
echo --- Forecast ---
.venv\Scripts\python.exe -m src.predict
if errorlevel 1 (
  echo Could not get new prices, so using the saved ones.
  .venv\Scripts\python.exe -m src.predict --offline || goto failed
)
start "Demo server - close this window to stop" /min .venv\Scripts\python.exe -m http.server 8765 --bind 127.0.0.1
timeout /t 2 /nobreak >nul
start "" http://127.0.0.1:8765
echo.
echo The app is open in your browser.
pause
exit /b 0

:nopython
echo Python was not found. Take a screenshot of this window and send it to Claude.
pause
exit /b 1

:failed
echo.
echo Something failed. Take a screenshot of this window and send it to Claude.
pause
exit /b 1
