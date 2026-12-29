"""Each user's own past questions, kept on this machine.

Reading is permission-checked again every time: an answer whose sources the user can no longer read
(access revoked, document deleted or superseded) is hidden.
"""
import hashlib
import json
from datetime import datetime
from pathlib import Path

from . import config
from .access import Directory


def _path(user: str, data_dir: Path | None) -> Path:
    name = hashlib.sha256(user.encode()).hexdigest()[:16]  # never build a path from raw input
    return (data_dir or config.DATA_DIR) / "history" / f"{name}.jsonl"


def add(user: str, question: str, answer, data_dir: Path | None = None) -> None:
    path = _path(user, data_dir)
    path.parent.mkdir(parents=True, exist_ok=True)
    entry = {"time": datetime.now().isoformat(timespec="seconds"), "question": question,
             "answer": answer.text, "refused": answer.refused,
             "sources": sorted({h.source for h in answer.cited})}
    with path.open("a", encoding="utf-8") as file:
        file.write(json.dumps(entry) + "\n")


def can_still_read(directory: Directory, user: str, sources: list[str]) -> bool:
    roles = set(directory.roles(user))
    entries = [directory.document(s) for s in sources]
    return all(roles & set(e["roles"]) and e["status"] == "current" for e in entries)


def load(user: str, directory: Directory, data_dir: Path | None = None) -> list[dict]:
    """Newest first."""
    path = _path(user, data_dir)
    if not path.exists():
        return []
    entries = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]
    for entry in entries:
        if not can_still_read(directory, user, entry["sources"]):
            entry.update(answer="Hidden: you no longer have access to a source of this answer.", sources=[])
    return entries[::-1]


def clear(user: str, data_dir: Path | None = None) -> None:
    _path(user, data_dir).unlink(missing_ok=True)
