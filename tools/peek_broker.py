"""Look at the REAL data on the teacher's broker (Task 1: investigate MQTT data).

Listens for some seconds, then prints:
  - which topics were seen
  - one raw example message per topic
  - every JSON key with its type and min..max value
  - which keys differ from coldchain/model.py
and saves everything to samples.json.

Usage:  python tools/peek_broker.py            (uses mqtt.digi2t.uz:8883 TLS)
        python tools/peek_broker.py --seconds 30
"""
import argparse
import json
import os
import ssl
import sys
import time
from collections import defaultdict

import paho.mqtt.client as mqtt

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from coldchain.model import FIELDS  # noqa: E402
META = ("device_id", "timestamp", "run_id", "sequence", "synthetic")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--host", default=os.environ.get("MQTT_HOST", "mqtt.digi2t.uz"))
    ap.add_argument("--port", type=int, default=int(os.environ.get("MQTT_PORT", 8883)))
    ap.add_argument("--no-tls", action="store_true")
    ap.add_argument("--topic", default="group06/#")
    ap.add_argument("--seconds", type=int, default=15)
    args = ap.parse_args()

    messages = []

    def on_connect(client, userdata, flags, reason_code, properties):
        print("connect result:", reason_code)
        if not reason_code.is_failure:
            client.subscribe(args.topic)
            print("subscribed to", args.topic)

    def on_message(client, userdata, msg):
        messages.append((msg.topic, msg.payload))

    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    if not args.no_tls:
        client.tls_set(cert_reqs=ssl.CERT_REQUIRED)
    client.on_connect = on_connect
    client.on_message = on_message
    print(f"connecting to {args.host}:{args.port} (TLS {'off' if args.no_tls else 'on'}) ...")
    client.connect(args.host, args.port, keepalive=30)
    client.loop_start()
    time.sleep(args.seconds)
    client.loop_stop()
    client.disconnect()

    print(f"\nreceived {len(messages)} messages in {args.seconds} s")
    if not messages:
        print("No data. Check the topic name and that the teacher's simulation is running.")
        return

    topics = defaultdict(int)
    examples = {}
    keys = {}
    bad_json = 0
    for topic, payload in messages:
        topics[topic] += 1
        try:
            data = json.loads(payload)
        except ValueError:
            bad_json += 1
            continue
        examples.setdefault(topic, data)
        if isinstance(data, dict):
            for k, v in data.items():
                info = keys.setdefault(k, {"types": set(), "min": None, "max": None, "values": set()})
                info["types"].add(type(v).__name__)
                if isinstance(v, (int, float)) and not isinstance(v, bool):
                    info["min"] = v if info["min"] is None else min(info["min"], v)
                    info["max"] = v if info["max"] is None else max(info["max"], v)
                elif len(info["values"]) < 5:
                    info["values"].add(str(v))

    print("\n== topics ==")
    for t, n in sorted(topics.items()):
        print(f"  {t}: {n} messages")
    print(f"  malformed JSON: {bad_json}")

    print("\n== one raw example per topic ==")
    for t, d in examples.items():
        print(f"--- {t}\n{json.dumps(d, indent=2, ensure_ascii=False)}")

    print("\n== keys seen ==")
    for k, info in sorted(keys.items()):
        rng = f"{info['min']}..{info['max']}" if info["min"] is not None else ", ".join(sorted(info["values"]))
        print(f"  {k:28s} {'/'.join(sorted(info['types'])):12s} {rng}")

    ours = set(META) | set(FIELDS)
    theirs = set(keys)
    print("\n== compared with coldchain/model.py ==")
    print("  in real data but NOT in our schema:", sorted(theirs - ours) or "none")
    print("  in our schema but NOT in real data:", sorted(ours - theirs) or "none")

    with open("samples.json", "w") as f:
        json.dump([{"topic": t, "payload": p.decode("utf-8", "replace")} for t, p in messages[:300]], f, indent=1)
    print("\nsaved first messages to samples.json")


if __name__ == "__main__":
    main()
