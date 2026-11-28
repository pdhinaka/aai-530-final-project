"""Build prompts, run batches of documents and log every call."""

import json
import uuid
from datetime import UTC, datetime

from signals import client as llm
from signals.data import (
    RUNS_DIR,
    load_document,
    load_org_profile,
    load_prompt,
    load_schema,
)
from signals.schema import parse_signal
from signals.verifier import verify_evidence

# Prompt versions that send the JSON schema as an enforced response_format.
SCHEMA_ENFORCED_VERSIONS = {"v2", "v3"}


def build_messages(version, document):
    system, user = load_prompt(version)
    profile = load_org_profile()

    # str.replace, not str.format: documents contain braces.
    def fill(s):
        return (s.replace("{{ORG_PROFILE}}", profile)
                 .replace("{{DOCUMENT}}", document))

    return [
        {"role": "system", "content": fill(system)},
        {"role": "user", "content": fill(user)},
    ]


def new_run_id(version, endpoint):
    stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
    short = endpoint.replace("databricks-", "")
    return f"{stamp}_{version}_{short}_{uuid.uuid4().hex[:4]}"


def run_one(client, doc_id, version, endpoint, run_id, temperature=0.0):
    document = load_document(doc_id)
    messages = build_messages(version, document)
    enforced = version in SCHEMA_ENFORCED_VERSIONS
    record = {
        "run_id": run_id,
        "timestamp_utc": datetime.now(UTC).isoformat(),
        "doc_id": doc_id,
        "prompt_version": version,
        "endpoint": endpoint,
        "temperature": temperature,
        "schema_enforced": enforced,
    }
    try:
        record.update(llm.call_model(
            client, endpoint, messages,
            schema=load_schema() if enforced else None,
            temperature=temperature,
        ))
    # Keep the batch going; an API failure is itself a result.
    except Exception as e:  # noqa: BLE001
        record.update({"raw": "", "api_error": f"{type(e).__name__}: {e}"})
        return record
    signal, error = parse_signal(record["raw"])
    record["signal"] = signal
    record["parse_error"] = error
    record["quote_checks"] = verify_evidence(signal, document)
    return record


def run_batch(doc_id_list, version, endpoint=llm.ENDPOINT_MAIN,
              temperature=0.0, client=None):
    """Run one prompt version over documents; append each record to
    eval/runs/<run_id>.jsonl."""
    client = client or llm.get_client()
    run_id = new_run_id(version, endpoint)
    RUNS_DIR.mkdir(parents=True, exist_ok=True)
    out_path = RUNS_DIR / f"{run_id}.jsonl"
    records = []
    for doc_id in doc_id_list:
        rec = run_one(client, doc_id, version, endpoint, run_id, temperature)
        with open(out_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        records.append(rec)
        status = rec.get("api_error") or rec.get("parse_error") or "ok"
        print(f"{doc_id} {version} {endpoint}: {status} "
              f"({rec.get('latency_s')}s)")
    print(f"Saved {len(records)} records to {out_path}")
    return records


def load_runs(pattern="*.jsonl"):
    records = []
    for path in sorted(RUNS_DIR.glob(pattern)):
        with open(path, encoding="utf-8") as f:
            records.extend(json.loads(line) for line in f if line.strip())
    return records


def summarize(records):
    """One flat row per record, for display as a table."""
    rows = []
    for r in records:
        s = r.get("signal") or {}
        checks = r.get("quote_checks") or []
        verified = sum(c["status"] in ("exact", "near") for c in checks)
        rows.append({
            "run_id": r["run_id"],
            "doc_id": r["doc_id"],
            "prompt_version": r["prompt_version"],
            "endpoint": r["endpoint"],
            "ok": not (r.get("api_error") or r.get("parse_error")),
            "error": r.get("api_error") or r.get("parse_error"),
            "category": s.get("category"),
            "relevance": s.get("relevance"),
            "n_quotes": len(checks),
            "quotes_verified": verified,
            "input_tokens": r.get("input_tokens"),
            "output_tokens": r.get("output_tokens"),
            "latency_s": r.get("latency_s"),
        })
    return rows
