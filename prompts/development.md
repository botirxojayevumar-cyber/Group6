# Group 06 development brief

Develop the educational Flask cold-chain dashboard. Subscribe through Paho to
group06/# and accept the three vehicle topics under group06/coldchain.
Validate the 12 telemetry fields (temperature_c, setpoint_c, humidity_percent, shock_g, tilt_deg, door_open, refrigeration_active, battery_percent, latitude, longitude, speed_kmh, cargo_weight_kg) and five metadata fields described
in knowledge/03_schema.md. Field names were confirmed on the real broker.

Show current readings, coordinates, connection and stale status. Detect temperature
excursions (start and end), excessive shocks, door-open and refrigeration-off
events, recorded when the condition starts. Draw the simulated route. Calculate excursion duration using
consecutive timestamps within one run and the configured maximum gap.
Store readings and events with a unique topic/run_id/sequence identity. Preserve
offline operation, thread-safe state and automatic reconnection. Provide
Matplotlib history charts and Flask JSON APIs.

Use fixed payloads and isolated SQLite in Pytest. Run tests after edits and
correct failures. Keep broker credentials outside source files. Leave changes
uncommitted for human review before publication.
