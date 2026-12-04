"""Offline end-to-end checks of the demo app's data path.

Everything here reads the committed call cache, runs and smoke files. The
Databricks profile is removed from the environment and no client is ever
created, so a miss would fail the test instead of calling a model.
"""

import backends
import pytest

from signals.client import ENDPOINT_MAIN
from signals.data import doc_ids, load_document, load_manifest
from signals.pipeline import build_messages
from signals.schema import parse_signal
from signals.verifier import verify_evidence

STATUSES = {"exact", "near", "not_found"}
HELD_DOC = "REG01"


@pytest.fixture(autouse=True)
def offline(monkeypatch):
    monkeypatch.delenv("DATABRICKS_CONFIG_PROFILE", raising=False)
    monkeypatch.delenv("DATABRICKS_HOST", raising=False)


def no_client():
    raise AssertionError("an offline test must not create a client")


def titles():
    return {r["doc_id"]: r["title"] for r in load_manifest()}


def cached_v3(doc_id):
    return backends.analyze(load_document(doc_id), doc_id, titles()[doc_id],
                            "v3", ENDPOINT_MAIN, client_factory=no_client)


@pytest.mark.parametrize("doc_id", doc_ids("dev"))
def test_cached_v3_70b_result_per_dev_document(doc_id):
    document = load_document(doc_id)
    record = cached_v3(doc_id)
    assert record["source"] == backends.SOURCE_CACHE
    assert record["parse_error"] is None
    signal, error = parse_signal(record["raw"])
    assert error is None
    assert signal == record["signal"]
    statuses = [c["status"] for c in record["quote_checks"]]
    assert statuses
    assert set(statuses) <= STATUSES
    # The saved statuses match a fresh check against the source text.
    assert record["quote_checks"] == verify_evidence(signal, document)


def test_four_dev_documents():
    assert len(doc_ids("dev")) == 4


def test_unverified_quote_holds_the_signal_for_review():
    held = cached_v3(HELD_DOC)
    assert "not_found" in [c["status"] for c in held["quote_checks"]]
    text = backends.brief_markdown([held], "test")
    ready, review = text.split("## Needs analyst review")
    assert "0 signals ready, 1 held" in ready
    assert titles()[HELD_DOC] in review
    assert titles()[HELD_DOC] not in ready.split("## Signals")[1]


def test_verified_signal_is_ready_not_held():
    clean = next(
        r for r in (cached_v3(d) for d in doc_ids("dev"))
        if r["signal"]["relevance"] in ("High", "Medium")
        and all(c["status"] in ("exact", "near")
                for c in r["quote_checks"])
    )
    text = backends.brief_markdown([clean], "test")
    ready, review = text.split("## Needs analyst review")
    assert "1 signals ready, 0 held" in ready
    assert review.strip() == "None."


def test_pasted_document_with_title_uses_the_cache_path(tmp_path):
    # A pasted copy of a dev document has the same messages as the dev
    # request, so it is served from the committed cache.
    document = load_document("MKT01")
    record = backends.analyze(
        document, backends.PASTED_ID, "My pasted note", "v3",
        ENDPOINT_MAIN, client_factory=no_client,
    )
    assert record["source"] == backends.SOURCE_CACHE
    assert record["parse_error"] is None
    # A cache hit keeps the title it was saved with, so the brief gets the
    # pasted title by the caller setting it, as the app does.
    text = backends.brief_markdown([{**record, "doc_id": "PASTED",
                                     "title": "My pasted note"}], "test")
    assert "My pasted note" in text


def test_pasted_document_not_in_cache_is_refused_offline(tmp_path):
    with pytest.raises(backends.NotCachedError):
        backends.analyze("An unseen note.", backends.PASTED_ID, "Note",
                         "v3", ENDPOINT_MAIN, cache_dir=tmp_path)


def test_committed_cache_covers_both_models_for_dev_documents():
    records = backends.load_cache()
    pairs = {(r["doc_id"], r["endpoint"]) for r in records}
    assert len(pairs) == 8
    for r in records:
        messages = build_messages(r["prompt_version"],
                                  load_document(r["doc_id"]))
        assert r["key"] == backends.cache_key(
            r["prompt_version"], r["endpoint"], messages)


def test_compare_data_loads():
    for version in ("v1", "v3"):
        for doc_id in doc_ids("dev"):
            record = backends.recorded_record(doc_id, version,
                                              ENDPOINT_MAIN)
            assert record is not None
            assert record["raw"]
    results = backends.load_results()
    assert {r["config"] for r in results} >= {"v1-70B", "v3-70B", "v3-8B"}
    smoke = backends.load_smoke()
    assert {r["backend"] for r in smoke} == {"databricks", "ollama"}
    assert all(r["latency_s"] is not None for r in smoke)
