# Teacher's broker parameters

| Parameter | Value |
|---|---|
| MQTT Broker | mqtt.digi2t.uz |
| TCP Port | 8883 |
| Encryption | TLS |
| Authentication | Anonymous |
| Data Format | JSON |
| Publishing Interval | 1 second |

Source: the table provided by the teacher. The client supports TLS: set `MQTT_TLS=1` (already in `.env.example`). Use `python tools/peek_broker.py` to check the real topics and fields.
