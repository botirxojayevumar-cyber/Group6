import json
import math
from dataclasses import dataclass
from datetime import datetime, timezone


@dataclass(frozen=True)
class Reading:
    topic: str
    device_id: str
    timestamp: datetime
    run_id: str
    sequence: int
    synthetic: bool
    temperature_c: float
    humidity_percent: float
    shock_g: float
    latitude: float
    longitude: float
    speed_kmh: float
    door_open: bool
    refrigeration_active: bool
    setpoint_c: float
    tilt_deg: float
    battery_percent: float
    cargo_weight_kg: float

    def public(self):
        from dataclasses import asdict
        result = asdict(self)
        result["timestamp"] = self.timestamp.isoformat()
        return result


FIELDS = ("temperature_c", "humidity_percent", "shock_g", "latitude", "longitude",
          "speed_kmh", "door_open", "refrigeration_active", "setpoint_c",
          "tilt_deg", "battery_percent", "cargo_weight_kg")


def topic_device(topic):
    parts = topic.split("/")
    if len(parts) != 3 or parts[:2] != ["group06", "coldchain"]:
        raise ValueError("unsupported topic")
    if parts[2] not in {"vehicle01", "vehicle02", "vehicle03"}:
        raise ValueError("unsupported device")
    return parts[2]


def parse_message(topic, payload):
    device = topic_device(topic)
    try:
        data = json.loads(payload)
    except (ValueError, UnicodeError, TypeError) as exc:
        raise ValueError("invalid JSON") from exc
    if not isinstance(data, dict):
        raise ValueError("expected JSON object")
    required = set(FIELDS) | {"device_id", "timestamp", "run_id", "sequence", "synthetic"}
    if required - data.keys():
        raise ValueError("missing fields: " + ", ".join(sorted(required - data.keys())))
    if data["device_id"] != device:
        raise ValueError("device_id does not match topic")
    if not isinstance(data["run_id"], str) or not data["run_id"].strip() or len(data["run_id"]) > 128:
        raise ValueError("invalid run_id")
    if type(data["sequence"]) is not int or not 0 <= data["sequence"] <= 2**63-1:
        raise ValueError("invalid sequence")
    for key in ("synthetic", "door_open", "refrigeration_active"):
        if type(data[key]) is not bool:
            raise ValueError("invalid " + key)
    try:
        stamp = datetime.fromisoformat(data["timestamp"].replace("Z", "+00:00"))
        if stamp.tzinfo is None:
            raise ValueError("timezone required")
        stamp = stamp.astimezone(timezone.utc)
    except (ValueError, TypeError, AttributeError) as exc:
        raise ValueError("invalid timestamp; timezone required") from exc
    bounds = {"humidity_percent": (0, 100), "latitude": (-90, 90),
              "longitude": (-180, 180), "speed_kmh": (0, 1000),
              "shock_g": (0, 1000), "battery_percent": (0, 100),
              "tilt_deg": (-180, 180), "cargo_weight_kg": (0, 100000)}
    numeric = {}
    for key in set(FIELDS) - {"door_open", "refrigeration_active"}:
        value = data[key]
        try:
            finite = type(value) in (int, float) and math.isfinite(value)
        except OverflowError:
            finite = False
        if not finite:
            raise ValueError("invalid " + key)
        if key in bounds and not bounds[key][0] <= value <= bounds[key][1]:
            raise ValueError("out of range: " + key)
        numeric[key] = float(value)
    return Reading(topic=topic, device_id=device, timestamp=stamp,
                   run_id=data["run_id"], sequence=data["sequence"],
                   synthetic=data["synthetic"], door_open=data["door_open"],
                   refrigeration_active=data["refrigeration_active"], **numeric)
