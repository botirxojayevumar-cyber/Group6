import pytest
from coldchain.config import Settings
from coldchain.store import Store
from coldchain.web import create_app


@pytest.fixture
def payload():
    return dict(device_id="vehicle01", timestamp="2026-12-24T12:00:00Z",
                run_id="test-run", sequence=1, synthetic=True,
                temperature_c=4.0, humidity_percent=65.0, shock_g=0.5,
                latitude=52.52, longitude=13.405, speed_kmh=45.0, door_open=False,
                refrigeration_active=True, setpoint_c=4.0,
                tilt_deg=1.5, battery_percent=90.0, cargo_weight_kg=750.0)


@pytest.fixture
def app(tmp_path):
    settings = Settings(database_url="sqlite:///" + (tmp_path / "test.db").as_posix(),
                        mqtt_enabled=False)
    store = Store(settings.database_url)
    application = create_app(settings, store, start_mqtt=False)
    yield application
    store.engine.dispose()


@pytest.fixture
def monitor(app):
    return app.extensions["monitor"]


@pytest.fixture
def topic():
    return "group06/coldchain/vehicle01"
