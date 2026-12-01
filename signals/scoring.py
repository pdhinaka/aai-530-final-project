"""Score run records against the answer key."""

import json

from signals.data import ROOT, load_labels

RUN_IDS_FILE = ROOT / "eval" / "eval_run_ids.json"
VERIFIED = ("exact", "near")


def load_eval_run_ids():
    """Return {config name: run_id} for the committed evaluation runs."""
    return json.loads(RUN_IDS_FILE.read_text(encoding="utf-8"))


def is_valid(record):
    return not (record.get("api_error") or record.get("parse_error"))


def score_config(records, gold=None):
    """Counts for one configuration. Category and relevance count only
    schema-valid outputs."""
    gold = gold or load_labels()
    n = len(records)
    valid = [r for r in records if is_valid(r)]
    checks = [c for r in records for c in (r.get("quote_checks") or [])]

    def matches(field, label):
        return sum(
            (r["signal"] or {}).get(field) == gold[r["doc_id"]][label]
            for r in valid
        )

    return {
        "n": n,
        "valid": len(valid),
        "category_correct": matches("category", "category_label"),
        "relevance_exact": matches("relevance", "relevance_label"),
        "quotes": len(checks),
        "quotes_verified": sum(c["status"] in VERIFIED for c in checks),
        "mean_input_tokens": sum(r.get("input_tokens") or 0
                                 for r in records) / n,
        "mean_output_tokens": sum(r.get("output_tokens") or 0
                                  for r in records) / n,
        "mean_latency_s": sum(r.get("latency_s") or 0 for r in records) / n,
    }


def consistency(first, second):
    """Documents with the same category and relevance in both runs."""
    def key(r):
        s = r.get("signal") or {}
        return s.get("category"), s.get("relevance")

    a = {r["doc_id"]: key(r) for r in first}
    b = {r["doc_id"]: key(r) for r in second}
    same = [d for d in a if d in b and a[d] == b[d]]
    return len(same), sorted(set(a) - set(same))
