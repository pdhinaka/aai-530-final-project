from collections import Counter

import pytest

from signals import data
from signals.pipeline import build_messages


def test_manifest_split_and_files():
    rows = data.load_manifest()
    assert Counter(r["split"] for r in rows) == {"dev": 4, "eval": 11}
    for r in rows:
        assert data.document_path(r["doc_id"]).is_file()


@pytest.mark.parametrize("version", ["v1", "v2", "v3"])
def test_prompt_versions_load(version):
    system, user = data.load_prompt(version)
    assert system
    assert "{{DOCUMENT}}" in user


def test_build_messages_fills_placeholders():
    messages = build_messages("v2", "DOC {with braces}")
    text = messages[0]["content"] + messages[1]["content"]
    assert "{{" not in text
    assert "DOC {with braces}" in messages[1]["content"]
    assert "Cascadia" in messages[0]["content"]


def test_dev_documents_load():
    for doc_id in data.doc_ids("dev"):
        assert data.load_document(doc_id).strip()
