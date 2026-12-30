# Group 06 — Cold Chain Logistics Monitoring

Educational real-time dashboard for three simulated refrigerated vehicles. Paho MQTT receives the teacher's messages, the app validates them, detects alarms, stores them with SQLAlchemy (MySQL in Docker, SQLite locally) and Flask shows live telemetry, coordinates, connection status, events and Matplotlib history charts.

> Synthetic classroom data. Not for real industrial cold-chain control.

## Team (Group 06)

| # | Member | GitHub | Part they present |
|---|---|---|---|
| 1 | Umarxo'ja Botirxo'jaev | [botirxojayevumar-cyber](https://github.com/botirxojayevumar-cyber) | Introduction; receiving data over MQTT with TLS; settings (`config.py`, `service.py`: start, on_connect, on_message); runs the live demo |
| 2 | Qobuljon Aliqulov | *add GitHub link* | Message validation and tests (`model.py`, `tests/`) |
| 3 | Shohruh Anvarjonov | [anvarjonovshoxrux743-dev](https://github.com/anvarjonovshoxrux743-dev) | Live dashboard, threads and JSON API (`service.py`: ingest, snapshot, lock; `web.py`; `dashboard.js`) |
| 4 | Faxriddin Bo'stonov | [faxriddinbostonov-commits](https://github.com/faxriddinbostonov-commits) | Alarms, database and charts (`analytics.py`, `store.py`, `database/init.sql`, `plots.py`) |
| 5 | Ozodbek Abrolov | [ozodbek1412](https://github.com/ozodbek1412) | RAG agent, Docker, Jenkins, GitHub and closing (`agent.py`, `knowledge/`, `Dockerfile`, `compose.yaml`, `Jenkinsfile`) |

## Teacher's broker

| Parameter | Value |
|---|---|
| Broker | `mqtt.digi2t.uz` |
| Port | `8883` |
| Encryption | TLS (`MQTT_TLS=1`) |
| Authentication | anonymous |
| Subscription | `group06/#` |
| Device topics | `group06/coldchain/vehicle01`, `vehicle02`, `vehicle03` |

These values are already in `.env.example`.

## Quick start (one double-click)

- **Windows:** double-click `run_windows.bat`
- **macOS:** double-click `run_mac.command` (if macOS blocks it: right-click → Open)

The script creates a virtual environment, installs the requirements, runs the tests, checks the real broker for 15 seconds (`logs/peek_output.txt`) and opens the dashboard at http://localhost:5050 (SQLite, no Docker needed). Keep the window open while the dashboard is in use.

## Run option 1 — Docker (recommended, any OS)

Needs only Docker Desktop.

```bash
cp .env.example .env          # Windows: copy .env.example .env
# open .env and set MYSQL_PASSWORD and MYSQL_ROOT_PASSWORD
docker compose up --build -d
```

Open http://localhost:5000. Compose starts MySQL 8.4 (tables from `database/init.sql`) and the dashboard. Stop with `docker compose down`.

## Run option 2 — Python 3.12 without Docker (SQLite)

Windows (PowerShell):

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
$env:MQTT_HOST="mqtt.digi2t.uz"; $env:MQTT_PORT="8883"; $env:MQTT_TLS="1"
.\.venv\Scripts\python.exe app.py
```

macOS / Linux:

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export MQTT_HOST=mqtt.digi2t.uz MQTT_PORT=8883 MQTT_TLS=1
python app.py
```

Open http://localhost:5000. Data is stored in `coldchain.db`. Without a broker the page still works and shows "MQTT disconnected". On macOS, port 5000 may be taken by AirPlay Receiver; turn it off in System Settings if the page does not open.

## Tests

```bash
python -m pytest -q                       # 42 tests, no broker needed
# or inside Docker, without installing Python:
docker build --target test -t coldchain-test .
docker run --rm -v "$PWD/artifacts:/artifacts" coldchain-test
```

Tests use fixed sample payloads and a temporary SQLite database. They cover validation, unsupported topics, malformed JSON, duplicates, alarms, excursion duration, the Flask API, charts, the RAG retrieval and the TLS client setup.

## Look at the real broker data

```bash
python tools/peek_broker.py --seconds 15
```

Prints the topics, one raw message per topic, every JSON key with its type and range, and the keys that differ from `coldchain/model.py`. Saves the messages to `samples.json`.

## Message schema

Metadata: `device_id`, `timestamp` (ISO-8601 with time zone), `run_id`, `sequence` (integer ≥ 0), `synthetic`.

| Field | Type | Unit |
|---|---|---|
| temperature_c | number | °C, cargo temperature |
| setpoint_c | number | °C, target temperature |
| humidity_percent | number | % (0–100) |
| shock_g | number | g (≥ 0) |
| tilt_deg | number | degrees |
| door_open | boolean | — |
| refrigeration_active | boolean | — |
| battery_percent | number | % (0–100) |
| latitude / longitude | number | degrees (±90 / ±180) |
| speed_kmh | number | km/h (≥ 0) |
| cargo_weight_kg | number | kg (≥ 0) |

Field names were taken from the real messages on the teacher's broker (`tools/peek_broker.py`, December 28, 2026); see `docs/payload-example.json`. All names live in `coldchain/model.py`. Invalid messages are rejected and counted; `device_id` must match the topic.

## Indicators and thresholds

| Variable | Default | Meaning |
|---|---|---|
| `TEMP_TOLERANCE` | 2 °C | excursion when \|temperature_c − setpoint_c\| is larger |
| `SHOCK_LIMIT` | 2.5 g | excessive shock when larger |
| `STALE_SECONDS` | 10 s | a vehicle is marked stale when its newest reading is older |
| `MAX_GAP_SECONDS` | 10 s | longer gaps are not counted in excursion duration |

Excursion duration adds the time between consecutive out-of-range readings of the same run.

Events (stored in MySQL and shown in the event history):

| Event | When |
|---|---|
| `temperature_excursion` | the cargo temperature leaves the tolerance band |
| `excursion_end` | the temperature is back inside the band |
| `excessive_shock` | every reading with shock above `SHOCK_LIMIT` |
| `door_open` | the door changes from closed to open |
| `refrigeration_off` | the refrigeration unit changes from on to off |

Duplicates (`topic`, `run_id`, `sequence`) are blocked by a UNIQUE key.

## API

- `GET /health` — HTTP check, works without MQTT
- `GET /api/status` — connection, latest reading per vehicle, stale flag, excursion seconds, rejected count
- `GET /api/history?device=vehicle01&hours=24` — stored readings (`hours` = 1, 24 or 168)
- `GET /api/events?device=vehicle01` — latest events
- `GET /plots/temperature_c.png`, `/plots/shock_g.png`, `/plots/route.png` — Matplotlib charts (`device`, `hours`); the route chart draws longitude against latitude

The page refreshes `/api/status` every 2 seconds and the charts every 30 seconds.

## RAG agent

```bash
python agent.py rebuild                                     # index knowledge/*.md
python agent.py query "MQTT subscription callbacks reconnect"
python agent.py setup                                       # install requirements.txt
python agent.py develop "Add a high-humidity alarm with tests" --model ollama_chat/qwen2.5-coder:7b
python agent.py test                                        # run pytest
python agent.py publish --message "Add high-humidity alarm"  # review, test, approve, push
```

`agent.py` splits the documents in `knowledge/` into sections and ranks them by term frequency (TF-IDF-like). `develop` passes the retrieved sections, `prompts/development.md` and the broker settings from the environment to Aider with a local Ollama model. Aider runs the tests after each change and corrects failures. Nothing is committed automatically: `publish` shows `git status` and `git diff`, runs the tests, and pushes only after a person answers `y`.

## Jenkins

Pipeline job → *Pipeline script from SCM* → this repository → `Jenkinsfile`. Stages: checkout → syntax check and tests in Docker (JUnit report) → build image → deploy container → `curl /health`. `pollSCM` checks for new commits every 2 minutes. Set `MQTT_HOST`, `MQTT_PORT=8883` and `MQTT_TLS=1` in the job environment. Credentials stay out of Git (`.env` is in `.gitignore`).

## Project structure

```
app.py                 entry point
coldchain/config.py    settings from environment variables
coldchain/model.py     topic and JSON validation -> Reading
coldchain/analytics.py alarm rules and excursion duration
coldchain/service.py   Monitor: MQTT client, thread-safe state
coldchain/store.py     SQLAlchemy storage, duplicate protection
coldchain/web.py       Flask routes
coldchain/plots.py     Matplotlib charts
coldchain/static/      dashboard JavaScript and CSS
tests/                 Pytest
agent.py, knowledge/, prompts/   RAG agent
tools/                 peek_broker.py, smoke_test.py
Dockerfile, compose.yaml, Jenkinsfile, database/init.sql
```
