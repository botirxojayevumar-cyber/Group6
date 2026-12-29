#!/bin/bash
# Double-click this file in Finder to set up and start the project on macOS.
cd "$(dirname "$0")" || exit 1
mkdir -p logs
echo "== 1/4 Python =="
if ! command -v python3 >/dev/null; then
  echo "python3 not found. Install Python 3.12 from https://www.python.org/downloads/ and run again."
  read -r -p "Press Enter to close"; exit 1
fi
python3 --version
[ -d .venv ] || python3 -m venv .venv
echo "== 2/4 Installing dependencies (first run takes 1-2 minutes) =="
.venv/bin/python -m pip install -q --upgrade pip >/dev/null
.venv/bin/python -m pip install -q -r requirements.txt || { echo "pip install failed"; read -r -p "Press Enter to close"; exit 1; }
echo "== 3/4 Tests =="
.venv/bin/python -m pytest -q 2>&1 | tee logs/test_output.txt | tail -3
echo "== 4/4 Real broker check (15 seconds) =="
.venv/bin/python tools/peek_broker.py --seconds 15 2>&1 | tee logs/peek_output.txt | tail -25
echo
echo "== Starting the dashboard on http://localhost:5050 (close this window to stop) =="
export MQTT_HOST=mqtt.digi2t.uz MQTT_PORT=8883 MQTT_TLS=1
(sleep 4; open "http://localhost:5050") &
.venv/bin/python -c "from app import app; app.run(host='127.0.0.1', port=5050, threaded=True, use_reloader=False)" 2>&1 | tee logs/app_output.txt
