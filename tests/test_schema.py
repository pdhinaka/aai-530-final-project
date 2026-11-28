import json

from signals.data import load_schema
from signals.schema import parse_signal, validate_signal

VALID = {
    "summary": "CMS finalized a rule.",
    "category": "Regulatory/policy",
    "relevance": "High",
    "relevance_rationale": "Affects prior authorization.",
    "business_impact": "Interpretation: could raise demand.",
    "opportunity_or_risk": "Both",
    "affected_products": ["Cascadia Auth"],
    "evidence": [{"claim": "Rule finalized.", "quote": "finalized"}],
    "monitor_next": ["Compliance date in 2027"],
}


def test_schema_requires_every_property():
    schema = load_schema()
    assert set(schema["required"]) == set(schema["properties"])


def test_valid_signal_has_no_problems():
    assert validate_signal(VALID) == []


def test_invalid_enum_and_missing_field_are_reported():
    bad = dict(VALID, category="Competitive",
               affected_products=["Electronic health records"])
    del bad["summary"]
    problems = validate_signal(bad)
    assert any("missing summary" in p for p in problems)
    assert any(p.startswith("category=") for p in problems)
    assert any(p.startswith("affected_products") for p in problems)


def test_parse_strips_code_fences():
    raw = "```json\n" + json.dumps(VALID) + "\n```"
    signal, error = parse_signal(raw)
    assert error is None
    assert signal["category"] == "Regulatory/policy"


def test_parse_reports_missing_json():
    assert parse_signal("no json here") == (None, "no JSON object found")
