# Group 06 Report — Cold Chain Logistics Monitoring

## Goal

An educational real-time dashboard for cold-chain monitoring based on MQTT, Flask and MySQL.

## Implementation

Paho MQTT (TLS, port 8883) receives the group 06 messages. `model.py` validates the topic, the JSON and every field, and checks that `device_id` matches the topic. `Monitor` keeps the latest readings behind a lock, because the MQTT thread and Flask threads share them. SQLAlchemy stores readings and events with a unique key on topic, run_id and sequence. Alarms are recorded when a condition starts: temperature excursion (and its end), excessive shock, door opened, refrigeration off. Flask provides JSON APIs and three Matplotlib charts: cargo temperature, shock and the simulated route. The page polls the API every two seconds.

## RAG

`agent.py` indexes the documents in `knowledge/` and retrieves the most relevant sections by query terms. Aider uses this context to change Python files and runs the tests. Commits happen only after a person reviews the changes.

## Testing

Offline tests use fixed payloads and a temporary SQLite database. They cover validation, duplicates, alarm events, excursion duration, the API, the three charts and the TLS client setup. Result: 42 tests passed (see `artifacts/junit.xml`).

## Teacher's data

- Broker: `mqtt.digi2t.uz`, port 8883, TLS, anonymous.
- Topics of the three devices: `group06/coldchain/vehicle01`, `vehicle02`, `vehicle03` (about one message per second each).
- 12 telemetry fields (checked on the real broker): temperature_c, setpoint_c, humidity_percent, shock_g, tilt_deg, door_open, refrigeration_active, battery_percent, latitude, longitude, speed_kmh, cargo_weight_kg. Metadata: device_id, timestamp, run_id, sequence, synthetic. Example: `docs/payload-example.json`.
- Observed in 15 seconds of real data: normal cargo temperature about 3.5–4 °C with setpoint 4.0 °C; abnormal readings up to 10.8 °C (temperature excursion), shocks up to 3.2 g, an open door, tilt up to 19.7°. All 46 messages passed validation.

## Deployment

Dockerfile, compose.yaml, Jenkinsfile and the MySQL init SQL are included. GitHub link: https://github.com/botirxojayevumar-cyber/Group6. Successful Jenkins build and dashboard screenshot: *attach.*

## Contributions

| Member | GitHub | Part they present |
|---|---|---|
| Umarxoja Botirxojayev | [botirxojayevumar-cyber](https://github.com/botirxojayevumar-cyber) | Overview and architecture; MQTT over TLS and message validation (`config.py`, `service.py`, `model.py`); live demo |
| Faxriddin Bo'stonov | [faxriddinbostonov-commits](https://github.com/faxriddinbostonov-commits) | Alarms and excursion time (`analytics.py`); database (`store.py`) |
| Shohruh Anvarjonov | [anvarjonovshoxrux743-dev](https://github.com/anvarjonovshoxrux743-dev) | Dashboard, JSON API and charts (`web.py`, `plots.py`, `templates/`, `dashboard.js`) |
| Ozodbek Abrolov | [ozodbek1412](https://github.com/ozodbek1412) | Tests (`tests/`); Docker and Compose; Jenkins pipeline; RAG agent (`agent.py`, `knowledge/`) |
| Qobuljon Aliqulov | *add GitHub link* | *fill in* |

Each member's commits are visible in the repository history.
