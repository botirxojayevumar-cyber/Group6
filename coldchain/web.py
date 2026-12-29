from flask import Flask, jsonify, request, render_template, Response
from datetime import datetime, timedelta, timezone
from .config import Settings
from .store import Store
from .service import Monitor

DEVICES = {"vehicle01", "vehicle02", "vehicle03"}


def create_app(settings=None, store=None, start_mqtt=True):
    settings = settings or Settings()
    store = store or Store(settings.database_url)
    store.initialize()
    monitor = Monitor(settings, store)
    app = Flask(__name__)
    app.extensions["monitor"] = monitor
    app.extensions["store"] = store

    @app.get("/")
    def index():
        return render_template("index.html")

    @app.get("/health")
    def health():
        return jsonify(status="ok")

    @app.get("/api/status")
    def status():
        return jsonify(monitor.snapshot())

    def selection():
        device = request.args.get("device")
        if device and device not in DEVICES:
            raise ValueError("unknown device")
        hours = int(request.args.get("hours", "24"))
        if hours not in (1, 24, 168):
            raise ValueError("hours must be 1, 24 or 168")
        return device, (datetime.now(timezone.utc) - timedelta(hours=hours)).isoformat()

    @app.get("/api/history")
    def history():
        try:
            device, start = selection()
        except ValueError as exc:
            return jsonify(error=str(exc)), 400
        return jsonify(readings=store.history(device, start))

    @app.get("/api/events")
    def events():
        device = request.args.get("device")
        if device and device not in DEVICES:
            return jsonify(error="unknown device"), 400
        return jsonify(events=store.event_history(device))

    @app.get("/plots/<metric>.png")
    def plot(metric):
        if metric not in ("temperature_c", "shock_g", "route"):
            return jsonify(error="unknown metric"), 404
        try:
            device, start = selection()
        except ValueError as exc:
            return jsonify(error=str(exc)), 400
        if not device:
            return jsonify(error="select one device"), 400
        from .plots import render
        return Response(render(store.chart_history(device, start), metric), mimetype="image/png")

    if start_mqtt:
        monitor.start()
    return app
