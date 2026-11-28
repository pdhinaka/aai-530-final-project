"""Check that quoted evidence appears in the source document."""

import difflib
import re

QUOTE_NEAR_THRESHOLD = 0.90

_QUOTE_CHARS = str.maketrans({
    "‘": "'", "’": "'", "“": '"', "”": '"',
    "–": "-", "—": "-", " ": " ",
})


def _normalize(s):
    return re.sub(r"\s+", " ", s.translate(_QUOTE_CHARS).lower()).strip()


def verify_quote(quote, document):
    """Classify a quote as exact, near (>=90% contiguous match) or
    not_found."""
    q, d = _normalize(quote), _normalize(document)
    if not q:
        return {"status": "empty", "score": 0.0}
    if q in d:
        return {"status": "exact", "score": 1.0}
    matcher = difflib.SequenceMatcher(None, q, d, autojunk=False)
    match = matcher.find_longest_match(0, len(q), 0, len(d))
    score = match.size / len(q)
    status = "near" if score >= QUOTE_NEAR_THRESHOLD else "not_found"
    return {"status": status, "score": round(score, 3)}


def verify_evidence(signal, document):
    results = []
    for item in (signal or {}).get("evidence", []) or []:
        if isinstance(item, dict):
            quote = item.get("quote", "")
        else:
            quote = str(item)
        results.append({"quote": quote, **verify_quote(quote, document)})
    return results
