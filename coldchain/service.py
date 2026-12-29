import logging
import threading
from datetime import datetime, timezone
from .model import parse_message
from .analytics import evaluate

log = logging.getLogger(__name__)


class Monitor:
    def __init__(self, settings, store):
        self.settings, self.store = settings, store
        self.lock = threading.RLock()
        self.latest = {}
        self.excursion_totals = {}
        self.current_excursions = {}
        self.connected = False
        self.client = None
        self.rejected = 0

    def ingest(self, topic, payload):
        try:
            reading = parse_message(topic, payload)
        except ValueError as exc:
            with self.lock:
                self.rejected += 1
            log.warning("Rejected message on %s: %s", topic, exc)
            return False
        with self.lock:
            previous = self.latest.get(reading.device_id)
            if previous and (reading.timestamp <= previous.timestamp or
                             (reading.run_id == previous.run_id and reading.sequence <= previous.sequence)):
                previous = None
            events, seconds = evaluate(reading, previous, self.settings)
            if not self.store.save(reading, events, seconds):
                return False
            current = self.latest.get(reading.device_id)
            if current is None or reading.timestamp > current.timestamp:
                self.latest[reading.device_id] = reading
                key = (reading.device_id, reading.run_id)
                self.excursion_totals[key] = self.excursion_totals.get(key, 0) + seconds
                was_outside = (abs(reading.temperature_c - reading.setpoint_c)
                               > self.settings.tolerance)
                continued = previous and seconds > 0
                self.current_excursions[reading.device_id] = (
                    self.current_excursions.get(reading.device_id, 0) + seconds
                    if was_outside and continued else 0)
            return True

    def snapshot(self):
        now = datetime.now(timezone.utc)
        with self.lock:
            devices = {}
            for device, reading in self.latest.items():
                age = (now - reading.timestamp).total_seconds()
                devices[device] = dict(reading.public(), stale=age > self.settings.stale_seconds,
                    excursion_seconds=self.current_excursions.get(device, 0),
                    total_excursion_seconds=self.excursion_totals.get((device, reading.run_id), 0))
            return {"connected": self.connected, "devices": devices,
                    "last_update": max((r.timestamp.isoformat() for r in self.latest.values()), default=None),
                    "rejected": self.rejected}

    def start(self):
        if not self.settings.mqtt_enabled or not self.settings.broker_host:
            return
        import paho.mqtt.client as mqtt
        client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
        if self.settings.username:
            client.username_pw_set(self.settings.username, self.settings.password)
        if self.settings.tls:
            import ssl
            client.tls_set(ca_certs=self.settings.ca_file or None, cert_reqs=ssl.CERT_REQUIRED)

        def on_connect(client, userdata, flags, reason_code, properties):
            with self.lock:
                self.connected = not reason_code.is_failure
            if self.connected:
                client.subscribe(self.settings.topic)

        def on_disconnect(client, userdata, flags, reason_code, properties):
            with self.lock:
                self.connected = False

        def on_message(client, userdata, message):
            try:
                self.ingest(message.topic, message.payload)
            except Exception:
                log.exception("Could not store MQTT reading")

        client.on_connect = on_connect
        client.on_disconnect = on_disconnect
        client.on_message = on_message
        client.reconnect_delay_set(min_delay=1, max_delay=30)
        self.client = client
        client.connect_async(self.settings.broker_host, self.settings.broker_port, 60)
        client.loop_start()

    def stop(self):
        if self.client:
            self.client.disconnect()
            self.client.loop_stop()
