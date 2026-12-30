"""Append-only event log with a hash chain, so edited or removed lines can be detected.

DEMO-GRADE: anyone who can write the file can rebuild the whole chain, and cutting lines off the end
is not detected. A real deployment needs a separate, write-only log store. Question and answer text
are deliberately not logged here.
"""
import hashlib
import json
from datetime import datetime
from pathlib import Path

from . import config


def _path(data_dir: Path | None) -> Path:
    return (data_dir or config.DATA_DIR) / "audit.jsonl"


def _digest(entry: dict) -> str:
    return hashlib.sha256(json.dumps(entry, sort_keys=True).encode()).hexdigest()


def read(data_dir: Path | None = None) -> list[dict]:
    path = _path(data_dir)
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]


def record(event: str, user: str, data_dir: Path | None = None, **details) -> None:
    path = _path(data_dir)
    path.parent.mkdir(parents=True, exist_ok=True)
    past = read(data_dir)
    entry = {"time": datetime.now().isoformat(timespec="seconds"), "event": event, "user": user,
             **details, "previous": past[-1]["hash"] if past else ""}
    entry["hash"] = _digest(entry)
    with path.open("a", encoding="utf-8") as file:
        file.write(json.dumps(entry) + "\n")


def intact(data_dir: Path | None = None) -> bool:
    previous = ""
    for entry in read(data_dir):
        body = {k: v for k, v in entry.items() if k != "hash"}
        if body["previous"] != previous or _digest(body) != entry["hash"]:
            return False
        previous = entry["hash"]
    return True
