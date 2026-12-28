import hashlib
import math
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.access import Directory  # noqa: E402
from src.generation import Completion  # noqa: E402
from src.ingestion import Chunk  # noqa: E402
from src.retrieval import Index  # noqa: E402


class WordEmbedder:
    """Deterministic bag-of-words vectors, so tests need no model download."""

    def documents(self, texts):
        vectors = []
        for text in texts:
            vector = [0.0] * 256
            for word in re.findall(r"[a-z]+", text.lower()):
                vector[hashlib.md5(word.encode()).digest()[0]] += 1
            norm = math.sqrt(sum(v * v for v in vector)) or 1
            vectors.append([v / norm for v in vector])
        return vectors

    def query(self, text):
        return self.documents([text])[0]


class FakeLLM:
    def __init__(self, reply="Meals are capped at 40 [1]."):
        self.reply, self.prompts = reply, []

    def complete(self, system, user):
        self.prompts.append(user)
        return Completion(self.reply)


@pytest.fixture
def index(tmp_path):
    index = Index(WordEmbedder(), tmp_path)
    for source, roles, text in [
        ("expenses.md", ["employee"], "Meal expenses are capped at 40 per day."),
        ("salaries.md", ["hr"], "Salary band three expenses and meal allowance for directors."),
        ("runbook.md", ["it_security"], "Incident meal expenses runbook for on call responders."),
    ]:
        index.add([Chunk(source, 1, "Limits", text)], roles, owner="owner")
    index.add([Chunk("orphan.md", 1, "", "Meal expenses with no access list.")], [], owner="")
    return index


@pytest.fixture
def directory(tmp_path):
    directory = Directory(tmp_path)
    directory.set_roles("new_hire", ["employee"])
    directory.set_roles("hr_owner", ["employee", "hr"])
    directory.set_roles("admin", ["employee", "it_security"])
    return directory
