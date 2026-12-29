# Group 6 MQTT data dictionary (from the teacher's broker)

## Telemetry fields
Each message on group06/coldchain/vehicle01..03 has 12 telemetry fields: temperature_c (cargo temperature, °C), setpoint_c (target temperature, °C), humidity_percent (%), shock_g (g), tilt_deg (degrees), door_open (boolean), refrigeration_active (boolean), battery_percent (%), latitude and longitude (degrees), speed_kmh (km/h), cargo_weight_kg (kg). All numeric values must be finite. Humidity and battery range from 0 to 100, latitude from -90 to 90, longitude from -180 to 180. Speed, shock and cargo weight must be nonnegative. Names were checked against real broker messages with tools/peek_broker.py.

## Metadata and alarms
Metadata includes device_id, timestamp with timezone, run_id, sequence and synthetic. Temperature excursion means the absolute difference between temperature_c and setpoint_c exceeds the tolerance. Events are stored when a condition starts: temperature_excursion, excursion_end, door_open (closed to open), refrigeration_off (refrigeration_active true to false); excessive_shock for every reading above the limit. Excursion duration accumulates intervals between consecutive outside readings within the same run, capped by the maximum allowed gap.
Source https://docs.python.org/3/library/json.html
