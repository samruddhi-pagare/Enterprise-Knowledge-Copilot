"""Is each sentence of an answer stated by the passages it cites?

Two checks, cheapest first:
1. Every number in the sentence must appear in the cited passages or in the question.
2. The local model, asked only to fact-check, must call the sentence SUPPORTED.

Chosen on the dev pairs in evals/. It checks support, not relevance: a true sentence that does not
answer the question passes.
"""
import re

NUMBER_WORDS = dict(zip("one two three four five six seven eight nine ten eleven twelve".split(),
                        map(str, range(1, 13))))

# A piece is a clause of its own only if it has a verb: "HR and the line manager" must not be split.
VERB = re.compile(r"\b(is|are|was|were|be|can|cannot|may|might|must|will|would|should|does|do|has|have)\b")

JUDGE_PROMPT = ("You check whether a source supports a statement. Reply with one word: SUPPORTED or "
                "UNSUPPORTED. UNSUPPORTED if the statement adds, changes or reverses anything, or is "
                "about something the source does not mention.")


def sentences(text: str) -> list[str]:
    """Sentences of a reply; a citation after the full stop stays with its sentence."""
    return [s for s in re.split(r"(?<=[.!?])\s+(?!\[)", text.strip()) if s]


def clauses(sentence: str) -> list[str]:
    """Split "X is A and can be B" so an added clause is judged on its own."""
    pieces = re.split(r"(,? (?:and|but|though) |; )", sentence)
    result = [pieces[0]]
    for joiner, piece in zip(pieces[1::2], pieces[2::2]):
        if VERB.search(piece) and len(result[-1].split()) > 2:
            result.append(piece)
        else:
            result[-1] += joiner + piece
    return result


def numbers(text: str) -> set[str]:
    text = text.lower().replace(",", "")
    text = re.sub(r"\b(" + "|".join(NUMBER_WORDS) + r")\b", lambda m: NUMBER_WORDS[m[1]], text)
    return set(re.findall(r"\d+(?:\.\d+)?", text))


def supported(llm, sentence: str, evidence: str, question: str) -> bool:
    if not numbers(sentence) <= numbers(evidence) | numbers(question):
        return False
    reply = llm.complete(JUDGE_PROMPT, f"Source:\n{evidence}\n\nStatement: {sentence}\n\nOne word:")
    return reply.text.strip().upper().startswith("SUPPORTED")
