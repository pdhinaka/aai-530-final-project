from signals.verifier import verify_evidence, verify_quote

DOC = (
    "Impacted payers — collectively “impacted payers” — "
    "are required to implement a Prior Authorization API.\n\n"
    "Decisions are due within 72 hours for expedited requests."
)


def test_exact_match_ignores_case_whitespace_and_curly_quotes():
    quote = 'collectively "IMPACTED   payers" - are required'
    assert verify_quote(quote, DOC)["status"] == "exact"


def test_near_match_tolerates_a_small_edit():
    quote = "Decisions are due within 72 hours for expedited request."
    result = verify_quote(quote, DOC)
    assert result["status"] == "near"
    assert 0.9 <= result["score"] < 1.0


def test_rewritten_quote_is_not_found():
    quote = "Payers must build a Prior Authorization API by 2027."
    assert verify_quote(quote, DOC)["status"] == "not_found"


def test_empty_quote():
    assert verify_quote("  ", DOC)["status"] == "empty"


def test_verify_evidence_checks_every_quote():
    signal = {"evidence": [
        {"claim": "a", "quote": "within 72 hours"},
        {"claim": "b", "quote": "this sentence is not in the document"},
    ]}
    statuses = [r["status"] for r in verify_evidence(signal, DOC)]
    assert statuses == ["exact", "not_found"]


def test_verify_evidence_handles_missing_signal():
    assert verify_evidence(None, DOC) == []
