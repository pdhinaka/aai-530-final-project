"""Model calls, call cache and recorded-run replay for the demo app.

The app calls the package's steps one by one (build_messages, call_model,
parse_signal, verify_evidence) instead of pipeline.run_batch, so a demo
never writes under eval/runs/. Every live call is saved to a JSON cache in
app/demo_cache/ (or APP_CACHE_DIR), keyed on everything that changes the request, so a retake
shows the same output instantly and offline.
"""

import contextlib
import csv
import hashlib
import json
import os
from datetime import UTC, datetime
from pathlib import Path

import signals.brief
from signals import client as llm
from signals.brief import build_brief
from signals.data import ROOT, RUNS_DIR, load_manifest, load_schema
from signals.pipeline import SCHEMA_ENFORCED_VERSIONS, build_messages
from signals.schema import parse_signal
from signals.verifier import verify_evidence

BACKEND = "databricks"
DEFAULT_CACHE_DIR = ROOT / "app" / "demo_cache"
SMOKE_DIR = ROOT / "eval" / "smoke"
RESULTS_FILE = ROOT / "eval" / "results_eval.csv"
MODELS = {
    "Llama 3.3 70B": llm.ENDPOINT_MAIN,
    "Llama 3.1 8B": llm.ENDPOINT_SMALL,
}
VERSIONS = ("v1", "v2", "v3")
MAX_TOKENS = 2500
PASTED_ID = "PASTED"
# A live call that has not answered by then is better replaced by the
# recorded run than waited for on camera.
CALL_TIMEOUT_S = 120

SOURCE_LIVE = "live call"
SOURCE_CACHE = "cache"
SOURCE_RECORDED = "recorded run"


def cache_dir_from_env(environ=None):
    """The call cache directory: APP_CACHE_DIR if set, else the default.

    Pointing APP_CACHE_DIR at an empty directory makes every request a
    live call without touching the committed cache.
    """
    environ = os.environ if environ is None else environ
    value = environ.get("APP_CACHE_DIR", "").strip()
    return Path(value).expanduser() if value else DEFAULT_CACHE_DIR


CACHE_DIR = cache_dir_from_env()


class NotCachedError(LookupError):
    """Raised when a request is not in the cache and the app is offline."""


def _sha256(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def credentials_configured():
    """True when the environment names a Databricks profile or host.

    get_client() reads the same variables, so without them the app runs
    offline and serves only the cache and recorded runs.
    """
    try:
        from dotenv import find_dotenv, load_dotenv
        load_dotenv(find_dotenv(usecwd=True))
    except ImportError:
        pass
    return bool(os.environ.get("DATABRICKS_CONFIG_PROFILE")
                or os.environ.get("DATABRICKS_HOST"))


def make_client():
    """Databricks client with no automatic retries: one click, one call."""
    return llm.get_client().with_options(
        max_retries=0, timeout=CALL_TIMEOUT_S
    )


def cache_key(version, model, messages, temperature=0.0,
              max_tokens=MAX_TOKENS, backend=BACKEND):
    """Everything that changes the request, with the messages hashed."""
    enforced = version in SCHEMA_ENFORCED_VERSIONS
    schema = (json.dumps(load_schema(), sort_keys=True)
              if enforced else None)
    system = next(m["content"] for m in messages if m["role"] == "system")
    user = next(m["content"] for m in messages if m["role"] == "user")
    return {
        "backend": backend,
        "model": model,
        "prompt_version": version,
        "temperature": float(temperature),
        "max_tokens": int(max_tokens),
        "schema_sha256": _sha256(schema) if schema else None,
        "system_sha256": _sha256(system),
        "user_sha256": _sha256(user),
    }


def key_hash(key):
    return _sha256(json.dumps(key, sort_keys=True))[:16]


def _cache_name(record):
    short = record["endpoint"].replace("databricks-", "")
    return (f"{record['doc_id']}_{record['prompt_version']}_{short}_"
            f"{record['key_hash']}.json")


def cache_lookup(key, cache_dir=CACHE_DIR):
    """Return the cached record for key, or None."""
    for path in Path(cache_dir).glob(f"*_{key_hash(key)}.json"):
        record = json.loads(path.read_text(encoding="utf-8"))
        if record.get("key") == key:
            return record
    return None


def cache_store(record, cache_dir=CACHE_DIR):
    cache_dir = Path(cache_dir)
    cache_dir.mkdir(parents=True, exist_ok=True)
    path = cache_dir / _cache_name(record)
    path.write_text(
        json.dumps(record, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    return path


def check_doc_id(doc_id):
    """Only dev documents and pasted text may be sent to a model."""
    if doc_id == PASTED_ID:
        return
    splits = {r["doc_id"]: r["split"] for r in load_manifest()}
    if splits.get(doc_id) != "dev":
        raise ValueError(f"{doc_id} is not a dev document; the eval set "
                         "is sealed and never sent from the app")


def analyze(document, doc_id, title, version="v3",
            model=llm.ENDPOINT_MAIN, temperature=0.0,
            max_tokens=MAX_TOKENS, client_factory=None,
            cache_dir=CACHE_DIR):
    """Signal for one document, from the cache or one live call.

    client_factory is called only on a cache miss; pass None to stay
    offline, which raises NotCachedError on a miss. The returned record
    carries "source": "cache" or "live call".
    """
    check_doc_id(doc_id)
    if not title.strip():
        raise ValueError("a document needs a title for the brief")
    messages = build_messages(version, document)
    key = cache_key(version, model, messages, temperature, max_tokens)
    cached = cache_lookup(key, cache_dir)
    if cached is not None:
        return {**cached, "source": SOURCE_CACHE}
    if client_factory is None:
        raise NotCachedError(
            f"{doc_id} {version} on {model} is not in the cache and the "
            "app is offline"
        )
    enforced = version in SCHEMA_ENFORCED_VERSIONS
    record = {
        "key": key,
        "key_hash": key_hash(key),
        "doc_id": doc_id,
        "title": title.strip(),
        "prompt_version": version,
        "endpoint": model,
        "temperature": float(temperature),
        "max_tokens": int(max_tokens),
        "schema_enforced": enforced,
        "timestamp_utc": datetime.now(UTC).isoformat(),
    }
    # API errors propagate to the caller and are not cached.
    record.update(llm.call_model(
        client_factory(), model, messages,
        schema=load_schema() if enforced else None,
        temperature=temperature, max_tokens=max_tokens,
    ))
    signal, error = parse_signal(record["raw"])
    record["signal"] = signal
    record["parse_error"] = error
    record["quote_checks"] = verify_evidence(signal, document)
    cache_store(record, cache_dir)
    return {**record, "source": SOURCE_LIVE}


def load_cache(cache_dir=CACHE_DIR):
    """Every cached record, sorted by file name."""
    return [
        {**json.loads(p.read_text(encoding="utf-8")),
         "source": SOURCE_CACHE}
        for p in sorted(Path(cache_dir).glob("*.json"))
    ]


def load_run(run_id, runs_dir=RUNS_DIR):
    """Records of one committed run, labeled as a recorded run."""
    path = Path(runs_dir) / f"{run_id}.jsonl"
    with open(path, encoding="utf-8") as f:
        return [
            {**json.loads(line), "source": SOURCE_RECORDED}
            for line in f if line.strip()
        ]


def list_runs(runs_dir=RUNS_DIR):
    """One summary row per committed run, oldest first."""
    splits = {r["doc_id"]: r["split"] for r in load_manifest()}
    rows = []
    for path in sorted(Path(runs_dir).glob("*.jsonl")):
        records = load_run(path.stem, runs_dir)
        docs = [r["doc_id"] for r in records]
        doc_splits = {splits.get(d, "unknown") for d in docs}
        rows.append({
            "run_id": path.stem,
            "date": records[0]["timestamp_utc"][:10] if records else "",
            "prompt_version": records[0]["prompt_version"] if records
            else "",
            "endpoint": records[0]["endpoint"] if records else "",
            "split": doc_splits.pop() if len(doc_splits) == 1 else "mixed",
            "n": len(records),
        })
    return rows


def recorded_record(doc_id, version, model, runs_dir=RUNS_DIR):
    """The latest committed record for one document and configuration."""
    for row in reversed(list_runs(runs_dir)):
        if row["prompt_version"] != version or row["endpoint"] != model:
            continue
        for r in load_run(row["run_id"], runs_dir):
            if r["doc_id"] == doc_id:
                return r
    return None


@contextlib.contextmanager
def _extra_titles(records):
    """Let build_brief find titles for pasted documents.

    build_brief looks titles up in the manifest, which has no row for
    pasted text, so the records' own titles are added for the call.
    """
    extra = [
        {"doc_id": r["doc_id"], "title": r["title"]}
        for r in records if r.get("title")
    ]
    original = signals.brief.load_manifest
    signals.brief.load_manifest = lambda: original() + extra
    try:
        yield
    finally:
        signals.brief.load_manifest = original


def brief_markdown(records, source_label):
    with _extra_titles(records):
        return build_brief(records, source_label)


def load_results(path=RESULTS_FILE):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def load_smoke(smoke_dir=SMOKE_DIR):
    """Flatten the committed smoke-test files to one row per call."""
    rows = []
    for path in sorted(Path(smoke_dir).glob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        for call in data.get("attempts", [data]):
            key = call["key"]
            label = key["model"]
            if key.get("reasoning_effort"):
                label += f" (reasoning_effort={key['reasoning_effort']})"
            rows.append({
                "file": path.name,
                "backend": key["backend"],
                "model": label,
                "doc_id": key["doc_id"],
                "prompt_version": key["prompt_version"],
                "schema_valid": call["parse_error"] is None,
                "parse_error": call["parse_error"],
                "quotes": [c["status"] for c in call["quote_checks"]],
                "input_tokens": call["input_tokens"],
                "output_tokens": call["output_tokens"],
                "latency_s": call["latency_s"],
            })
    return rows
