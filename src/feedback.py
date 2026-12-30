"""Thumbs up/down, appended to a local file in the gitignored data folder.

Questions can contain personal data, so this file is never committed. There is no retention policy.
"""
import json
from datetime import datetime
from pathlib import Path

from . import config


def record(user: str, question: str, answer: str, refused: bool, helpful: bool,
           data_dir: Path | None = None, comment: str = "") -> None:
    path = (data_dir or config.DATA_DIR) / "feedback.jsonl"
    path.parent.mkdir(parents=True, exist_ok=True)
    entry = {"time": datetime.now().isoformat(timespec="seconds"), "user": user, "question": question,
             "answer": answer, "refused": refused, "helpful": helpful, "comment": comment}
    with path.open("a", encoding="utf-8") as file:
        file.write(json.dumps(entry) + "\n")
