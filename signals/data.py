"""Paths and loaders for configuration, prompts, documents and labels."""

import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COMPANY = "cascadia"
CONFIG_DIR = ROOT / "configs" / COMPANY
PROMPTS_DIR = ROOT / "prompts"
DATA_DIR = ROOT / "data"
RUNS_DIR = ROOT / "eval" / "runs"
# Answer key for scoring: agreed labels after labeler reconciliation.
LABELS_FILE = ROOT / "eval" / "labels_final.csv"

# Llama 3.3 70B has a 128K-token context; ~4 chars/token leaves room
# for the prompt.
MAX_DOC_CHARS = 300_000


def load_text(path):
    return Path(path).read_text(encoding="utf-8")


def load_org_profile():
    return load_text(CONFIG_DIR / "profile.md")


def load_schema():
    return json.loads(load_text(CONFIG_DIR / "signal_schema.json"))


def load_prompt(version):
    """Return (system, user_template) from prompts/<version>.md."""
    text = load_text(PROMPTS_DIR / f"{version}.md")
    match = re.search(
        r"^# SYSTEM\s*\n(.*?)^# USER\s*\n(.*)$", text, re.DOTALL | re.MULTILINE
    )
    if not match:
        raise ValueError(
            f"{version}.md must contain '# SYSTEM' and '# USER' sections"
        )
    return match.group(1).strip(), match.group(2).strip()


def load_manifest():
    with open(DATA_DIR / "manifest.csv", newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def doc_ids(split=None):
    return [
        r["doc_id"]
        for r in load_manifest()
        if split is None or r["split"] == split
    ]


def document_path(doc_id):
    for r in load_manifest():
        if r["doc_id"] == doc_id:
            return DATA_DIR / r["split"] / f"{doc_id}.txt"
    raise KeyError(f"{doc_id} is not in data/manifest.csv")


def load_document(doc_id):
    text = load_text(document_path(doc_id))
    if len(text) > MAX_DOC_CHARS:
        raise ValueError(
            f"{doc_id} is {len(text):,} chars; over MAX_DOC_CHARS. "
            "Trim the source deliberately."
        )
    return text


def load_labels():
    """Return {doc_id: row} from the final answer key."""
    with open(LABELS_FILE, newline="", encoding="utf-8-sig") as f:
        return {r["doc_id"]: r for r in csv.DictReader(f)}
