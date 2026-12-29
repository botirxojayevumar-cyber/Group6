import agent


def test_retrieval_finds_mqtt_document(tmp_path, monkeypatch):
    monkeypatch.setattr(agent, "INDEX", tmp_path / "index.json")
    assert agent.rebuild() >= 10
    results = agent.retrieve("MQTT subscription callbacks reconnect")
    assert results
    assert results[0]["source"] == "01_mqtt.md"


def test_retrieval_finds_storage_document(tmp_path, monkeypatch):
    monkeypatch.setattr(agent, "INDEX", tmp_path / "index.json")
    results = agent.retrieve("MySQL SQLAlchemy transactions unique constraint")
    assert any(r["source"] == "04_storage.md" for r in results)
