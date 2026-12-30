"""Thumbs up/down, kept in a local file in the gitignored data folder, one entry per rated answer.

Questions can contain personal data, so this file is never committed. There is no retention policy.
"""
import json
from datetime import datetime
from pathlib import Path

from . import config


def record(user: str, question: str, answer: str, refused: bool, helpful: bool,
           data_dir: Path | None = None, comment: str = "", rating_id: str = "") -> None:
    """Save a rating. One with the same rating_id replaces the earlier one, so adding a reason or
    changing the thumb does not count twice."""
    path = (data_dir or config.DATA_DIR) / "feedback.jsonl"
    path.parent.mkdir(parents=True, exist_ok=True)
    entry = {"time": datetime.now().isoformat(timespec="seconds"), "user": user, "question": question,
             "answer": answer, "refused": refused, "helpful": helpful, "comment": comment,
             "rating_id": rating_id}
    lines = path.read_text(encoding="utf-8").split("\n") if path.exists() else []
    kept = [line for line in lines if line and not (rating_id and json.loads(line).get("rating_id") == rating_id)]
    temporary = path.with_suffix(".tmp")
    temporary.write_text("".join(line + "\n" for line in [*kept, json.dumps(entry)]), encoding="utf-8")
    temporary.replace(path)
