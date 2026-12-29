"""Check a real local HTTP server without a broker or external database."""
import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import time
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]


def main():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    with tempfile.TemporaryDirectory() as tmp:
        env = dict(os.environ, MQTT_ENABLED="0",
                   DATABASE_URL="sqlite:///" + (Path(tmp) / "smoke.db").as_posix())
        code = (f"from waitress import serve; from coldchain.web import create_app; "
                f"serve(create_app(), host='127.0.0.1', port={port}, threads=4)")
        proc = subprocess.Popen([sys.executable, "-c", code], cwd=ROOT, env=env,
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            for attempt in range(30):
                try:
                    with urlopen(f"http://127.0.0.1:{port}/health", timeout=2) as response:
                        assert response.status == 200
                    break
                except OSError:
                    if proc.poll() is not None or attempt == 29:
                        raise
                    time.sleep(0.5)
            for path in ("/", "/api/status", "/api/events"):
                with urlopen(f"http://127.0.0.1:{port}{path}", timeout=5) as response:
                    assert response.status == 200
            print("HTTP smoke test passed: /health, /, /api/status, /api/events")
        finally:
            proc.terminate()
            proc.wait(timeout=10)


if __name__ == "__main__":
    main()
