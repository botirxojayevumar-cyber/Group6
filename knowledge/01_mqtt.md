# MQTT and Paho Python

## Subscription and callbacks
Use the Paho MQTT Python client with CallbackAPIVersion.VERSION2. Connect asynchronously and run the network loop. Subscribe to group06/# after a successful connection, including on reconnect. The application accepts only group06/coldchain/vehicle01 through vehicle03. on_message receives a topic and bytes payload. Protect shared state with a lock when Flask requests read it while the MQTT loop updates it.
Source https://eclipse.dev/paho/files/paho.mqtt.python/html/client.html

## Message validation
Decode JSON into an object. Match device_id to the topic suffix. Require a timezone-aware timestamp, run_id, nonnegative integer sequence and boolean synthetic flag. Reject malformed values and retain the last valid reading. Deduplicate using topic, run_id and sequence.
Source https://docs.python.org/3/library/json.html

## TLS connection and reconnect
The teacher broker mqtt.digi2t.uz uses port 8883 with TLS and anonymous access. Call client.tls_set(cert_reqs=ssl.CERT_REQUIRED) before connect; the system CA certificates verify the broker. client.reconnect_delay_set(min_delay=1, max_delay=30) makes Paho retry after a lost connection, waiting longer each time. on_disconnect marks the dashboard as disconnected; on_connect subscribes again. Broker host, port and TLS come from MQTT_HOST, MQTT_PORT and MQTT_TLS environment variables.
Source https://eclipse.dev/paho/files/paho.mqtt.python/html/client.html#paho.mqtt.client.Client.tls_set
