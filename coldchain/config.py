import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    broker_host: str = os.getenv("MQTT_HOST", "")
    broker_port: int = int(os.getenv("MQTT_PORT", "1883"))
    username: str = os.getenv("MQTT_USERNAME", "")
    password: str = os.getenv("MQTT_PASSWORD", "")
    tls: bool = os.getenv("MQTT_TLS", "0") == "1"
    ca_file: str = os.getenv("MQTT_CA_FILE", "")
    topic: str = "group06/#"
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///coldchain.db")
    tolerance: float = float(os.getenv("TEMP_TOLERANCE", "2"))
    shock_limit: float = float(os.getenv("SHOCK_LIMIT", "2.5"))
    stale_seconds: float = float(os.getenv("STALE_SECONDS", "10"))
    max_gap: float = float(os.getenv("MAX_GAP_SECONDS", "10"))
    mqtt_enabled: bool = os.getenv("MQTT_ENABLED", "1") == "1"
