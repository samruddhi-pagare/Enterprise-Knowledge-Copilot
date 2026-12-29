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


# The model saying what the sources lack. It is not a claim the sources can support, so it is never
# shown or judged; the answer carries a standard note instead.
ABSENCE = re.compile(r"(?i)\b(not (specified|mentioned|covered|stated|addressed)|no mention|"
                     r"(does|do) not (say|mention|specify))\b")
JOINER = re.compile(r"(,? (?:and|but|though|while) |; )")
SOURCE_PHRASE = re.compile(r"(?i),?\s*\b(?:according to|as (?:stated|mentioned) in|as per) source \[?(\d+)\]?,?")
STOP = set("what when where which with from that this have does your they them their there will would "
           "should must many much long about into than then also only".split())


def content_words(text: str) -> set[str]:
    return {w.rstrip("s") for w in re.findall(r"[a-z]{3,}", text.lower()) if w not in STOP
            and w not in ("the", "and", "for", "are", "you", "can", "how", "get", "our", "may", "not")}


def source_phrases_to_citations(text: str) -> str:
    """Turn "According to source 1, X." into "X. [1]"."""
    result = []
    for sentence in sentences(text):
        numbers_named = SOURCE_PHRASE.findall(sentence)
        if numbers_named:
            sentence = SOURCE_PHRASE.sub("", sentence).strip()
            sentence = sentence[:1].upper() + sentence[1:] + "".join(f" [{n}]" for n in numbers_named)
        result.append(sentence)
    return " ".join(result)


def drop_absence_clauses(text: str) -> tuple[str, bool]:
    """Remove "... is not mentioned" clauses, keeping any citation they carried."""
    kept_sentences, dropped = [], False
    for sentence in sentences(text):
        pieces = JOINER.split(sentence)
        bad = [p for p in pieces[::2] if ABSENCE.search(p)]
        if not bad:
            kept_sentences.append(sentence)
            continue
        dropped = True
        good = [p for p in pieces[::2] if not ABSENCE.search(p)]
        if good:
            markers = "".join(m for p in bad for m in re.findall(r"\s*\[\d+\]", p))
            kept_sentences.append(" and ".join(good).rstrip(" ,.") + "." + markers)
    return " ".join(kept_sentences), dropped


def sentences(text: str) -> list[str]:
    """Sentences of a reply; a citation after the full stop stays with its sentence."""
    return [s for s in re.split(r"(?<=[.!?])\s+(?!\[)|(?<=[.!?] \[\d\])\s+", text.strip()) if s]


def _split(sentence: str) -> list[tuple[str, str]]:
    """(joiner, clause) pairs; the first joiner is empty."""
    pieces = re.split(r"(,? (?:and|but|though) |; )", sentence)
    result = [("", pieces[0])]
    for joiner, piece in zip(pieces[1::2], pieces[2::2]):
        if VERB.search(piece) and len(result[-1][1].split()) > 2:
            result.append((joiner, piece))
        else:
            result[-1] = (result[-1][0], result[-1][1] + joiner + piece)
    return result


def clauses(sentence: str) -> list[str]:
    """Split "X is A and can be B" so an added clause is judged on its own."""
    return [piece for _, piece in _split(sentence)]


def numbers(text: str) -> set[str]:
    text = text.lower().replace(",", "")
    text = re.sub(r"\b(" + "|".join(NUMBER_WORDS) + r")\b", lambda m: NUMBER_WORDS[m[1]], text)
    return set(re.findall(r"\d+(?:\.\d+)?", text))


def supported(llm, sentence: str, evidence: str, question: str) -> bool:
    if not numbers(sentence) <= numbers(evidence) | numbers(question):
        return False
    reply = llm.complete(JUDGE_PROMPT, f"Source:\n{evidence}\n\nStatement: {sentence}\n\nOne word:")
    return reply.text.strip(" \n*_#`'\"").upper().startswith("SUPPORTED")


def supported_part(llm, sentence: str, evidence: str, question: str) -> str:
    """The sentence if every clause is supported; else what can safely be kept of it, or "".

    Only leading clauses are kept, and only when the dropped part was added with "and" or ";".
    Dropping a "but ..." clause could remove a condition and turn a true answer into a false one.
    """
    kept = ""
    for joiner, clause in _split(sentence):
        if not supported(llm, clause, evidence, question):
            if kept and joiner.strip(" ,") in ("and", ";"):
                return kept.rstrip(" ,;.") + "."
            return ""
        kept += joiner + clause
    return kept
