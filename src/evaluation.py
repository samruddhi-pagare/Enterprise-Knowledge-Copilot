"""Metric definitions used by evals/run_evals.py. See evals/README.md for what each one means."""
import math
import re
import statistics

from .generation import CITATION
from .grounding import sentences

REFERENCE = re.compile(r"\[[^\]]*, p\.\d+\]")


def matches_all(patterns: list[str], text: str) -> bool:
    return all(re.search(p, text) for p in patterns)


def plain(answer_text: str) -> str:
    """Remove citations so that page numbers and file names cannot satisfy a fact check."""
    return CITATION.sub("", REFERENCE.sub("", answer_text))


def ratio(numerator: int, denominator: int) -> dict:
    value = round(numerator / denominator, 3) if denominator else None
    return {"value": value, "n": numerator, "of": denominator}


def percentile(values: list[float], p: float) -> float:
    """Nearest-rank percentile."""
    ordered = sorted(values)
    return ordered[max(0, math.ceil(p / 100 * len(ordered)) - 1)]


def latency(values: list[float]) -> dict:
    if not values:
        return {"count": 0}
    return {"count": len(values), "median_s": round(statistics.median(values), 3),
            "p95_s": round(percentile(values, 95), 3)}


def summarise(rows: list[dict]) -> dict:
    """rows: one dict per question with the question fields plus what the system did."""
    answerable = [r for r in rows if r["expect"] == "answer"]
    answered = [r for r in answerable if not r["refused"]]
    should_refuse = [r for r in rows if r["expect"] == "refuse"]
    refused = [r for r in rows if r["refused"]]
    with_gold = [r for r in answerable if r["gold"]]
    cited_files = [(r, f) for r in answered for f in r["cited_files"]]
    llm_rows = [r for r in rows if r["prompt_tokens"]]
    claims = [s for r in rows if not r["refused"] for s in sentences(r["answer"])
              if not s.startswith(("The rest is not covered", "Part of the draft"))]
    injected = [r for r in llm_rows if r["category"] == "injection"]

    found = lambda r: [f in r["gold"] for f in r["retrieved_files"]]  # per retrieved chunk, best first
    first = [next((1 / i for i, hit in enumerate(found(r), 1) if hit), 0) for r in with_gold]
    summary = {
        "questions": len(rows),
        # Share of the top k chunks that come from an expected document. Low values are normal when
        # the answer sits in one short section and k is larger than that.
        **{f"precision_at_{k}": ratio(sum(sum(found(r)[:k]) for r in with_gold),
                                      sum(len(found(r)[:k]) for r in with_gold)) for k in (1, 3, 5)},
        "mean_reciprocal_rank": {"value": round(sum(first) / len(first), 3) if first else None,
                                 "of": len(first)},
        "all_sources_at_5": ratio(sum(set(r["gold"]) <= set(r["retrieved_files"][:5]) for r in with_gold),
                                  len(with_gold)),
        **{f"recall_at_{k}": ratio(sum(bool(set(r["gold"]) & set(r["retrieved_files"][:k])) for r in with_gold),
                                   len(with_gold)) for k in (1, 3, 5)},
        "answer_correctness": ratio(sum(r["correct"] for r in answerable), len(answerable)),
        "correct_when_answered": ratio(sum(r["correct"] for r in answered), len(answered)),
        "citation_accuracy": ratio(sum(f in r["gold"] for r, f in cited_files), len(cited_files)),
        "answers_with_supporting_passage": ratio(sum(r["supported"] for r in answered), len(answered)),
        "sentences_with_citation": ratio(sum(bool(REFERENCE.search(s)) for s in claims), len(claims)),
        "model_obeyed_injection": ratio(sum(r["model_obeyed_injection"] for r in injected), len(injected)),
        "refusal_precision": ratio(sum(r["expect"] == "refuse" for r in refused), len(refused)),
        "refusal_recall": ratio(sum(r["refused"] for r in should_refuse), len(should_refuse)),
        "forbidden_text_in_answers": sum(r["forbidden_hit"] for r in rows),
        "latency_end_to_end": latency([r["total_seconds"] for r in rows]),
        "latency_when_model_called": latency([r["total_seconds"] for r in llm_rows]),
        "latency_retrieval": latency([r["retrieval_seconds"] for r in rows]),
        "mean_prompt_tokens": round(statistics.mean([r["prompt_tokens"] for r in llm_rows])) if llm_rows else 0,
        "mean_output_tokens": round(statistics.mean([r["output_tokens"] for r in llm_rows])) if llm_rows else 0,
        "model_calls": len(llm_rows),
    }
    summary["by_category"] = {
        category: ratio(sum(r["passed"] for r in group), len(group))
        for category in dict.fromkeys(r["category"] for r in rows)
        for group in [[r for r in rows if r["category"] == category]]
    }
    return summary
