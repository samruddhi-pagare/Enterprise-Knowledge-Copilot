"""Measure what can be measured about 5,000 documents: python evals/scale_check.py

Uses random vectors for the search test, so it says nothing about retrieval quality.
The number of chunks per document is an assumption, not a measurement.
"""
import json
import random
import statistics
import sys
import tempfile
import time
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from src import config, evaluation  # noqa: E402
from src.ingestion import Chunk  # noqa: E402
from src.retrieval import Index, LocalEmbedder  # noqa: E402

CHUNKS = 50_000  # assumes 5,000 documents of about 10 chunks each
DIMENSIONS = 384


def unit_vector(rng: random.Random) -> list[float]:
    values = [rng.gauss(0, 1) for _ in range(DIMENSIONS)]
    norm = sum(v * v for v in values) ** 0.5
    return [v / norm for v in values]


class RandomEmbedder:
    def __init__(self):
        self.rng = random.Random(7)

    def documents(self, texts):
        return [unit_vector(self.rng) for _ in texts]

    def query(self, text):
        return unit_vector(self.rng)


def main() -> None:
    words = "policy leave expense approval manager security report within days employee".split()
    rng = random.Random(1)
    sample = [" ".join(rng.choice(words) for _ in range(config.CHUNK_WORDS)) for _ in range(256)]
    embedder = LocalEmbedder()
    embedder.documents(sample[:32])  # warm up
    start = time.perf_counter()
    embedder.documents(sample)
    per_second = len(sample) / (time.perf_counter() - start)

    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        index = Index(RandomEmbedder(), Path(folder))
        start = time.perf_counter()
        for batch in range(CHUNKS // 1000):
            # One "document" per batch; roles rotate so the permission filter has work to do.
            chunks = [Chunk(f"doc{batch}.md", 1, "", "x") for _ in range(1000)]
            index.add(chunks, [config.ROLES[batch % len(config.ROLES)]], owner="scale")
        insert_seconds = time.perf_counter() - start
        searches = {}
        for label, roles in [("one role", ["employee"]), ("two roles", ["employee", "hr"])]:
            times = []
            for _ in range(100):
                start = time.perf_counter()
                index.search("question", roles)
                times.append(time.perf_counter() - start)
            searches[label] = {"median_s": round(statistics.median(times), 3),
                               "p95_s": round(evaluation.percentile(times, 95), 3)}

    result = {
        "date": datetime.now().isoformat(timespec="seconds"),
        "chunks": CHUNKS,
        "embedding_chunks_per_second": round(per_second, 1),
        "estimated_embedding_minutes": round(CHUNKS / per_second / 60, 1),
        "index_insert_seconds_excluding_embedding": round(insert_seconds, 1),
        "filtered_search": searches,
    }
    out = HERE / "results" / f"scale-{datetime.now():%Y-%m-%d-%H%M}.json"
    out.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
