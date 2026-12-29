"""RAG-enabled coding agent for group 06 (Cold Chain Logistics Monitoring).

Actions:
  rebuild   index the documents in knowledge/
  query     show the documentation sections that match a question
  setup     install the application dependencies (requirements.txt)
  develop   retrieved docs + development prompt -> Aider (local Ollama model);
            Aider runs the tests after each change and fixes failures
  test      run the automated tests
  publish   show git status and diff, run the tests, ask a person to approve,
            then commit and push (nothing is published without "y")
"""
import argparse
import collections
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
DOCS = ROOT / "knowledge"
INDEX = ROOT / ".rag-index.json"

# Broker parameters come from the environment, never from the source code.
BROKER = {
    "host": os.getenv("MQTT_HOST", "mqtt.digi2t.uz"),
    "port": os.getenv("MQTT_PORT", "8883"),
    "tls": os.getenv("MQTT_TLS", "1"),
    "topic_prefix": "group06/#",
}
TEST_COMMAND = [sys.executable, "-m", "pytest", "-q"]


def tokens(text):
    return re.findall(r"[a-z0-9_]+", text.lower())


def rebuild():
    chunks = []
    for path in sorted(DOCS.glob("*.md")):
        content = path.read_text(encoding="utf-8")
        sections = re.split(r"(?m)^## ", content)
        for part in sections[1:] if len(sections) > 1 else sections:
            if part.strip():
                chunks.append({"source": path.name, "text": part.strip()})
    if not chunks:
        raise RuntimeError("No knowledge documents found")
    INDEX.write_text(json.dumps(chunks, ensure_ascii=False, indent=2), encoding="utf-8")
    return len(chunks)


def retrieve(query, count=4):
    if not INDEX.exists():
        rebuild()
    chunks = json.loads(INDEX.read_text(encoding="utf-8"))
    bags = [collections.Counter(tokens(c["text"])) for c in chunks]
    freq = collections.Counter(t for bag in bags for t in bag)
    query_terms = set(tokens(query))
    def score(bag):
        return sum((1 + math.log(bag[t])) * math.log(1 + len(bags) / (1 + freq[t]))
                   for t in query_terms if bag[t]) / math.sqrt(max(1, sum(bag.values())))
    ranked = sorted(zip(map(score, bags), chunks), key=lambda x: x[0], reverse=True)
    return [chunk for value, chunk in ranked[:count] if value > 0]


def publish(args):
    """Git publication with human approval: review, test, confirm, commit, push."""
    def git(*parts):
        return subprocess.call(["git", *parts], cwd=ROOT)
    git("status", "--short")
    git("diff", "--stat")
    if subprocess.call(TEST_COMMAND, cwd=ROOT) != 0:
        print("Tests failed: nothing was published. Fix the code first.")
        return 1
    answer = input("Review the changes above. Publish them to GitHub? [y/N] ").strip().lower()
    if answer != "y":
        print("Not published. The changes stay in the working folder.")
        return 0
    message = args.message or input("Commit message: ").strip() or "Update cold chain dashboard"
    if git("add", "-A") or git("commit", "-m", message):
        return 1
    return git("push", args.remote, args.branch)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["rebuild", "query", "setup", "develop", "test", "publish"])
    parser.add_argument("prompt", nargs="?", default="MQTT cold chain Flask")
    parser.add_argument("--model", default=os.getenv("AIDER_MODEL", "ollama_chat/qwen2.5-coder:7b"))
    parser.add_argument("--files", nargs="+", default=["coldchain/config.py", "coldchain/model.py", "coldchain/analytics.py",
                        "coldchain/service.py", "coldchain/store.py", "coldchain/web.py",
                        "coldchain/plots.py", "coldchain/static/dashboard.js",
                        "tests/test_monitor.py"])
    parser.add_argument("--test-command", default=f'"{sys.executable}" -m pytest -q')
    parser.add_argument("--message", help="commit message for publish")
    parser.add_argument("--remote", default="origin")
    parser.add_argument("--branch", default="main")
    args = parser.parse_args()
    if args.action == "rebuild":
        print("Indexed chunks:", rebuild())
    elif args.action == "query":
        for chunk in retrieve(args.prompt):
            print("\n---", chunk["source"], "---\n", chunk["text"])
    elif args.action == "setup":
        return subprocess.call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"], cwd=ROOT)
    elif args.action == "test":
        return subprocess.call(TEST_COMMAND, cwd=ROOT)
    elif args.action == "publish":
        return publish(args)
    else:
        context = "\n\n".join(c["text"] for c in retrieve(args.prompt))
        requirements = (ROOT / "prompts" / "development.md").read_text(encoding="utf-8")
        broker = (f"MQTT broker (from environment variables): host {BROKER['host']}, port {BROKER['port']}, "
                  f"TLS {BROKER['tls']}, subscription {BROKER['topic_prefix']}. Never write credentials into code.\n")
        prompt = (requirements + "\n" + broker + "User request: " + args.prompt + "\nFollow the project schema and constraints in knowledge/. "
                  "Run tests and correct failures. Review changes before any publication.\n"
                  "Retrieved documentation:\n" + context)
        command = ["aider", "--model", args.model, "--no-auto-commits",
                   "--test-cmd", args.test_command, "--auto-test", "--message", prompt, *args.files]
        try:
            return subprocess.call(command, cwd=ROOT)
        except FileNotFoundError:
            print("Install Aider and start Ollama before running develop.", file=sys.stderr)
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
