import json
from datetime import timedelta
import pytest
from coldchain.model import parse_message
from coldchain.analytics import evaluate


def test_valid_payload(topic, payload):
    r = parse_message(topic, json.dumps(payload).encode())
    assert r.device_id == "vehicle01"
    assert r.timestamp.utcoffset() == timedelta(0)
    assert r.temperature_c == 4


@pytest.mark.parametrize("bad", ["group05/coldchain/vehicle01", "group06/other/vehicle01",
                                 "group06/coldchain/vehicle04", "group06/coldchain/vehicle01/x"])
def test_unsupported_topic(bad, payload):
    with pytest.raises(ValueError):
        parse_message(bad, json.dumps(payload))


@pytest.mark.parametrize("bad", [b"{", b"null", b"[]", b"\xff"])
def test_invalid_json(bad, topic):
    with pytest.raises(ValueError):
        parse_message(topic, bad)


def test_missing_field(topic, payload):
    del payload["humidity_percent"]
    with pytest.raises(ValueError, match="missing"):
        parse_message(topic, json.dumps(payload))


@pytest.mark.parametrize("field,value", [("device_id","vehicle02"), ("sequence",True),
    ("humidity_percent",101), ("latitude",91), ("shock_g",-1), ("speed_kmh","45"),
    ("door_open",1), ("temperature_c",float("nan")), ("timestamp","2026-01-01"),
    ("run_id","")])
def test_invalid_fields(field, value, topic, payload):
    payload[field] = value
    with pytest.raises(ValueError):
        parse_message(topic, json.dumps(payload))


def test_duplicate_and_retrieval(monitor, topic, payload):
    encoded = json.dumps(payload)
    assert monitor.ingest(topic, encoded)
    assert not monitor.ingest(topic, encoded)
    rows = monitor.store.history("vehicle01")
    assert len(rows) == 1
    assert rows[0]["sequence"] == 1


def test_new_run_allows_same_sequence(monitor, topic, payload):
    assert monitor.ingest(topic, json.dumps(payload))
    payload["run_id"] = "second"
    assert monitor.ingest(topic, json.dumps(payload))
    assert len(monitor.store.history()) == 2


def test_alarm_and_duration(monitor, topic, payload):
    payload.update(temperature_c=9, shock_g=3, door_open=True)
    assert monitor.ingest(topic, json.dumps(payload))
    payload.update(sequence=2, timestamp="2026-12-24T12:00:03Z")
    assert monitor.ingest(topic, json.dumps(payload))
    rows = monitor.store.history()
    assert rows[0]["excursion_seconds"] == 3
    assert rows[1]["excursion_seconds"] == 0
    assert {e["kind"] for e in monitor.store.event_history()} == {
        "temperature_excursion", "excessive_shock", "door_open"}


def test_gap_and_run_reset(monitor, topic, payload):
    payload["temperature_c"] = 10
    monitor.ingest(topic, json.dumps(payload))
    payload.update(sequence=2, timestamp="2026-12-24T12:01:00Z")
    monitor.ingest(topic, json.dumps(payload))
    assert monitor.store.history()[0]["excursion_seconds"] == 0
    payload.update(sequence=1, run_id="next", timestamp="2026-12-24T12:01:02Z")
    monitor.ingest(topic, json.dumps(payload))
    assert monitor.store.history()[0]["excursion_seconds"] == 0


def test_threshold_boundary(monitor, topic, payload):
    payload.update(temperature_c=6, shock_g=2.5)
    r = parse_message(topic, json.dumps(payload))
    assert evaluate(r, None, monitor.settings) == ([], 0)


def test_bad_message_does_not_crash(monitor, topic, payload):
    assert not monitor.ingest(topic, b"{")
    assert monitor.ingest(topic, json.dumps(payload))
    assert monitor.snapshot()["rejected"] == 1


def test_flask_empty(app):
    client = app.test_client()
    assert client.get("/").status_code == 200
    assert client.get("/health").json == {"status": "ok"}
    assert client.get("/api/status").json["devices"] == {}
    assert client.get("/api/events").json == {"events": []}


def test_api_live(app, monitor, topic, payload):
    monitor.ingest(topic, json.dumps(payload))
    result = app.test_client().get("/api/status").json
    assert result["devices"]["vehicle01"]["temperature_c"] == 4
    assert result["last_update"] is not None


@pytest.mark.parametrize("url", ["/api/history?device=bad", "/api/history?hours=no",
    "/api/events?device=bad", "/plots/shock_g.png", "/plots/shock_g.png?device=bad"])
def test_bad_selection(app, url):
    assert app.test_client().get(url).status_code == 400


def test_chart_png(app):
    response = app.test_client().get("/plots/shock_g.png?device=vehicle01&hours=1")
    assert response.status_code == 200
    assert response.data.startswith(b"\x89PNG")


def test_history_filter(monitor, topic, payload):
    monitor.ingest(topic, json.dumps(payload))
    assert monitor.store.history("vehicle02") == []
    assert monitor.store.history("vehicle01", start="2099-01-01") == []


def test_tls_client_for_teacher_broker(tmp_path, monkeypatch):
    # The teacher's broker mqtt.digi2t.uz:8883 accepts only TLS connections.
    import paho.mqtt.client as mqtt
    from coldchain.config import Settings
    from coldchain.service import Monitor
    from coldchain.store import Store
    started = {}
    monkeypatch.setattr(mqtt.Client, "connect_async", lambda self, *a, **k: started.update(args=a))
    monkeypatch.setattr(mqtt.Client, "loop_start", lambda self: None)
    settings = Settings(broker_host="mqtt.digi2t.uz", broker_port=8883, tls=True,
                        database_url="sqlite:///" + (tmp_path / "t.db").as_posix())
    monitor = Monitor(settings, Store(settings.database_url))
    monitor.start()
    assert monitor.client._ssl is True
    assert started["args"][:2] == ("mqtt.digi2t.uz", 8883)


def kinds(monitor):
    return [e["kind"] for e in reversed(monitor.store.event_history())]   # oldest first


def test_door_event_only_when_door_opens(monitor, topic, payload):
    for seq, door in [(1, False), (2, True), (3, True), (4, False), (5, True)]:
        payload.update(sequence=seq, timestamp=f"2026-12-24T12:00:0{seq}Z", door_open=door)
        assert monitor.ingest(topic, json.dumps(payload))
    assert kinds(monitor) == ["door_open", "door_open"]


def test_excursion_start_and_end_events(monitor, topic, payload):
    for seq, temp in [(1, 4.0), (2, 9.0), (3, 9.5), (4, 4.2)]:
        payload.update(sequence=seq, timestamp=f"2026-12-24T12:00:0{seq}Z", temperature_c=temp)
        assert monitor.ingest(topic, json.dumps(payload))
    assert kinds(monitor) == ["temperature_excursion", "excursion_end"]
    assert monitor.snapshot()["devices"]["vehicle01"]["total_excursion_seconds"] == 1


def test_refrigeration_off_alarm(monitor, topic, payload):
    payload["refrigeration_active"] = False
    assert monitor.ingest(topic, json.dumps(payload))
    payload.update(sequence=2, timestamp="2026-12-24T12:00:01Z")
    assert monitor.ingest(topic, json.dumps(payload))
    assert kinds(monitor) == ["refrigeration_off"]


def test_route_chart_png(app, monitor, topic, payload):
    from datetime import datetime, timezone
    now = datetime.now(timezone.utc).replace(microsecond=0)
    for seq in (1, 2, 3):
        payload.update(sequence=seq, timestamp=now.isoformat(), latitude=41.3 + seq / 100)
        monitor.ingest(topic, json.dumps(payload))
    response = app.test_client().get("/plots/route.png?device=vehicle01&hours=1")
    assert response.status_code == 200
    assert response.data.startswith(b"\x89PNG")
