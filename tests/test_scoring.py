from signals.brief import build_brief
from signals.scoring import consistency, score_config

GOLD = {
    "REG02": {"category_label": "Regulatory/policy", "relevance_label": "High"},
    "DEC02": {"category_label": "Regulatory/policy", "relevance_label": "Low"},
}


def record(doc_id, category, relevance, statuses, parse_error=None):
    signal = {
        "summary": "s", "category": category, "relevance": relevance,
        "relevance_rationale": "r", "business_impact": "Interpretation: i",
        "opportunity_or_risk": "Both", "affected_products": ["None"],
        "evidence": [], "monitor_next": ["m"],
    }
    return {
        "doc_id": doc_id, "signal": signal, "parse_error": parse_error,
        "quote_checks": [{"quote": "q", "status": s} for s in statuses],
        "input_tokens": 10, "output_tokens": 2, "latency_s": 1.0,
    }


def test_score_counts_only_valid_outputs():
    records = [
        record("REG02", "Regulatory/policy", "High", ["exact", "not_found"]),
        record("DEC02", "Regulatory/policy", "Low", ["exact"],
               parse_error="bad enum"),
    ]
    s = score_config(records, GOLD)
    assert (s["valid"], s["category_correct"], s["relevance_exact"]) == (
        1, 1, 1)
    assert (s["quotes_verified"], s["quotes"]) == (2, 3)


def test_consistency_lists_changed_documents():
    a = [record("REG02", "Regulatory/policy", "High", [])]
    b = [record("REG02", "Regulatory/policy", "Medium", [])]
    assert consistency(a, b) == (0, ["REG02"])


def test_brief_holds_unverified_and_drops_low():
    records = [
        record("REG02", "Regulatory/policy", "High", ["not_found"]),
        record("DEC02", "Regulatory/policy", "Low", ["exact"]),
    ]
    brief = build_brief(records, "test")
    ready, review = brief.split("## Needs analyst review")
    assert "BHIN 23-068" not in ready and "BHIN 23-068" in review
    assert "[Low]" not in brief
