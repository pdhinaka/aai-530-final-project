import json
from pathlib import Path
from types import SimpleNamespace

import backends
import pytest

from signals import brief
from signals.client import ENDPOINT_MAIN, ENDPOINT_SMALL
from signals.data import load_document
from signals.pipeline import build_messages

DOC = "Payers must answer prior authorization requests within 72 hours."
SIGNAL = {
    "summary": "A rule sets prior authorization deadlines.",
    "category": "Regulatory/policy",
    "relevance": "High",
    "relevance_rationale": "Timelines drive demand for Cascadia Auth.",
    "business_impact": "Interpretation: more automated review.",
    "opportunity_or_risk": "Opportunity",
    "affected_products": ["Cascadia Auth"],
    "evidence": [{"claim": "Deadline", "quote": "within 72 hours"}],
    "monitor_next": ["Final guidance"],
}


class FakeClient:
    """Stands in for the OpenAI client and counts calls."""

    def __init__(self, raw):
        self.calls = 0
        self.chat = SimpleNamespace(
            completions=SimpleNamespace(create=self._create))
        self._raw = raw

    def _create(self, **kwargs):
        self.calls += 1
        return SimpleNamespace(
            choices=[SimpleNamespace(
                message=SimpleNamespace(content=self._raw),
                finish_reason="stop")],
            model="fake-model",
            usage=SimpleNamespace(prompt_tokens=100, completion_tokens=50),
        )


def no_client():
    raise AssertionError("a cache hit must not create a client")


def test_cache_key_changes_with_every_request_setting():
    messages = build_messages("v3", DOC)
    base = backends.cache_key("v3", ENDPOINT_MAIN, messages)
    assert base == backends.cache_key("v3", ENDPOINT_MAIN, messages)
    variants = [
        backends.cache_key("v3", ENDPOINT_SMALL, messages),
        backends.cache_key("v3", ENDPOINT_MAIN, messages, temperature=0.5),
        backends.cache_key("v3", ENDPOINT_MAIN, messages, max_tokens=100),
        backends.cache_key("v3", ENDPOINT_MAIN, build_messages("v3", "x")),
        backends.cache_key("v2", ENDPOINT_MAIN, build_messages("v2", DOC)),
    ]
    hashes = {backends.key_hash(k) for k in [base, *variants]}
    assert len(hashes) == 6


def test_cache_key_has_no_schema_for_v1():
    key = backends.cache_key("v1", ENDPOINT_MAIN, build_messages("v1", DOC))
    assert key["schema_sha256"] is None


def test_live_call_is_cached_then_served_without_a_client(tmp_path):
    fake = FakeClient(json.dumps(SIGNAL))
    first = backends.analyze(DOC, "MKT01", "Title", cache_dir=tmp_path,
                             client_factory=lambda: fake)
    assert first["source"] == backends.SOURCE_LIVE
    assert first["parse_error"] is None
    assert [c["status"] for c in first["quote_checks"]] == ["exact"]
    assert len(list(tmp_path.glob("MKT01_v3_*.json"))) == 1

    second = backends.analyze(DOC, "MKT01", "Title", cache_dir=tmp_path,
                              client_factory=no_client)
    assert second["source"] == backends.SOURCE_CACHE
    assert second["signal"] == first["signal"]
    assert fake.calls == 1


def test_offline_miss_raises(tmp_path):
    with pytest.raises(backends.NotCachedError):
        backends.analyze(DOC, "MKT01", "Title", cache_dir=tmp_path)


def test_eval_documents_are_refused(tmp_path):
    with pytest.raises(ValueError, match="sealed"):
        backends.analyze(DOC, "REG02", "Title", cache_dir=tmp_path,
                         client_factory=no_client)


def test_pasted_document_needs_a_title_and_reaches_the_brief(tmp_path):
    with pytest.raises(ValueError, match="title"):
        backends.analyze(DOC, backends.PASTED_ID, " ", cache_dir=tmp_path)
    fake = FakeClient(json.dumps(SIGNAL))
    record = backends.analyze(DOC, backends.PASTED_ID, "My pasted note",
                              cache_dir=tmp_path,
                              client_factory=lambda: fake)
    original = brief.load_manifest
    text = backends.brief_markdown([record], "test")
    assert "My pasted note" in text
    assert "1 signals ready" in text
    assert brief.load_manifest is original


def test_run_loader_reads_committed_runs():
    runs = backends.list_runs()
    assert len(runs) >= 8
    dev = [r for r in runs if r["split"] == "dev"]
    assert {r["prompt_version"] for r in dev} == {"v1", "v2", "v3"}
    records = backends.load_run(dev[0]["run_id"])
    assert len(records) == dev[0]["n"]
    assert {r["source"] for r in records} == {backends.SOURCE_RECORDED}


def test_recorded_record_finds_a_dev_run():
    record = backends.recorded_record("MKT01", "v3", ENDPOINT_MAIN)
    assert record["doc_id"] == "MKT01"
    assert record["prompt_version"] == "v3"
    assert backends.recorded_record("MKT01", "v3", "no-such-model") is None


def test_committed_cache_serves_mkt01_offline(monkeypatch):
    monkeypatch.delenv("DATABRICKS_CONFIG_PROFILE", raising=False)
    record = backends.analyze(load_document("MKT01"), "MKT01", "MKT01",
                              client_factory=no_client)
    assert record["source"] == backends.SOURCE_CACHE
    assert record["endpoint"] == ENDPOINT_MAIN
    assert record["parse_error"] is None


def test_smoke_files_load():
    rows = backends.load_smoke()
    assert {r["backend"] for r in rows} == {"databricks", "ollama"}
    assert all(r["doc_id"] == "MKT01" for r in rows)


def test_cache_dir_can_be_overridden(tmp_path):
    assert backends.cache_dir_from_env({}) == backends.DEFAULT_CACHE_DIR
    blank = {"APP_CACHE_DIR": "  "}
    assert backends.cache_dir_from_env(blank) == backends.DEFAULT_CACHE_DIR
    custom = {"APP_CACHE_DIR": str(tmp_path)}
    assert backends.cache_dir_from_env(custom) == Path(tmp_path)
