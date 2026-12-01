"""Assemble a weekly brief from one run's signals."""

from signals.data import load_manifest

RANK = {"High": 0, "Medium": 1}
VERIFIED = ("exact", "near")


def _section(record, title):
    s = record["signal"]
    lines = [
        f"### [{s['relevance']}] {title} ({s['category']})",
        f"- Summary: {s['summary']}",
        f"- Why it matters: {s['relevance_rationale']}",
        f"- {s['business_impact']}",
        f"- Opportunity or risk: {s['opportunity_or_risk']}",
        f"- Affected products: {', '.join(s['affected_products'])}",
        f"- Monitor next: {'; '.join(s['monitor_next'])}",
    ]
    for c in record.get("quote_checks") or []:
        lines.append(f"- Evidence ({c['status']}): \"{c['quote']}\"")
    return "\n".join(lines)


def build_brief(records, source_label):
    """High and Medium signals, highest first. A signal with any
    unverified quote goes to "Needs analyst review". Low signals and
    invalid outputs are left out."""
    titles = {r["doc_id"]: r["title"] for r in load_manifest()}
    keep = [
        r for r in records
        if r.get("signal") and not r.get("parse_error")
        and r["signal"].get("relevance") in RANK
    ]
    keep.sort(key=lambda r: (RANK[r["signal"]["relevance"]], r["doc_id"]))

    def verified(r):
        checks = r.get("quote_checks") or []
        return bool(checks) and all(c["status"] in VERIFIED for c in checks)

    ready = [r for r in keep if verified(r)]
    review = [r for r in keep if not verified(r)]
    out = [
        "# Weekly brief: Cascadia Clinical Decisions",
        "",
        (f"Source: {source_label}. {len(ready)} signals ready, "
         f"{len(review)} held for analyst review because a quote could "
         "not be verified in the source. Business impact is the model's "
         "interpretation, not established fact."),
        "",
        "## Signals",
        "",
    ]
    out += [_section(r, titles[r["doc_id"]]) + "\n" for r in ready]
    out += ["## Needs analyst review", ""]
    out += [_section(r, titles[r["doc_id"]]) + "\n" for r in review]
    if not review:
        out.append("None.")
    return "\n".join(out).rstrip() + "\n"
