@echo off
REM Double-click this file in Windows Explorer to set up and start the project.
chcp 65001 >nul
cd /d "%~dp0"
set PYTHONUTF8=1
if not exist logs mkdir logs

echo == 1/4 Python ==
set "PY="
where py >nul 2>nul
if %errorlevel%==0 set "PY=py -3"
if not defined PY (
  where python >nul 2>nul
  if not errorlevel 1 set "PY=python"
)
if not defined PY (
  echo Python not found. Install Python 3.12 from https://www.python.org/downloads/
  echo During setup tick "Add python.exe to PATH", then run this file again.
  pause
  exit /b 1
)
%PY% --version
if not exist ".venv\Scripts\python.exe" %PY% -m venv .venv
set "VPY=.venv\Scripts\python.exe"

echo == 2/4 Installing dependencies (first run takes 1-2 minutes) ==
"%VPY%" -m pip install -q --upgrade pip >nul
"%VPY%" -m pip install -q -r requirements.txt
if errorlevel 1 (
  echo pip install failed. Check the internet connection and run again.
  pause
  exit /b 1
)

echo == 3/4 Tests ==
"%VPY%" -m pytest -q
"%VPY%" -m pytest -q > logs\test_output.txt 2>&1

echo == 4/4 Real broker check (15 seconds) ==
"%VPY%" tools\peek_broker.py --seconds 15 > logs\peek_output.txt 2>&1
findstr /c:"connect result" /c:"received" /c:"in real data" /c:"in our schema" logs\peek_output.txt

echo.
echo == Starting the dashboard on http://localhost:5050 (close this window to stop) ==
set MQTT_HOST=mqtt.digi2t.uz
set MQTT_PORT=8883
set MQTT_TLS=1
start "" cmd /c "timeout /t 5 >nul & start http://localhost:5050"
"%VPY%" -c "from app import app; app.run(host='127.0.0.1', port=5050, threaded=True, use_reloader=False)"
pause
