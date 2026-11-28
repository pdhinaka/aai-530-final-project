# Databricks notebook source
# MAGIC %md
# MAGIC # 01 · Run strategic signals
# MAGIC Runs prompt versions over a split of the source documents with a
# MAGIC Databricks Foundation Model endpoint and saves every call to
# MAGIC `eval/runs/` for reproducibility.
# MAGIC
# MAGIC | Prompt | What it adds |
# MAGIC |---|---|
# MAGIC | **v1** | Baseline: field list only, no organization context, JSON not enforced |
# MAGIC | **v2** | Cascadia organization profile, field-by-field instructions, JSON schema enforced |
# MAGIC | **v3** | v2 plus grounding rules written from v2's dev-set problems (see `eval/dev_observations.md`) |
# MAGIC
# MAGIC Set the widgets, then **Run all**.

# COMMAND ----------

# MAGIC %pip install -U "databricks-sdk[openai]" openai httpx
# MAGIC %restart_python

# COMMAND ----------

dbutils.widgets.text("versions", "v1,v2,v3", "Prompt versions (comma-separated)")
dbutils.widgets.dropdown("split", "dev", ["dev", "eval", "all"], "Document split")
dbutils.widgets.dropdown(
    "endpoint",
    "databricks-meta-llama-3-3-70b-instruct",
    [
        "databricks-meta-llama-3-3-70b-instruct",
        "databricks-meta-llama-3-1-8b-instruct",
    ],
    "Model endpoint",
)

VERSIONS = [
    v.strip() for v in dbutils.widgets.get("versions").split(",") if v.strip()
]
SPLIT = dbutils.widgets.get("split")
ENDPOINT = dbutils.widgets.get("endpoint")

# COMMAND ----------

import os
import sys

import pandas as pd

# The repository root (parent of notebooks/) must be importable.
notebook_dir = os.path.dirname(
    dbutils.notebook.entry_point.getDbutils()
    .notebook().getContext().notebookPath().get()
)
sys.path.insert(0, os.path.dirname("/Workspace" + notebook_dir))

from signals import client as llm
from signals import data, pipeline

client = llm.get_client()
manifest = pd.DataFrame(data.load_manifest())
doc_list = data.doc_ids(split=None if SPLIT == "all" else SPLIT)
print(f"{len(doc_list)} documents x {VERSIONS} on {ENDPOINT}")
display(manifest[manifest.doc_id.isin(doc_list)][
    ["doc_id", "title", "source", "category", "split"]
])

# COMMAND ----------

# MAGIC %md
# MAGIC ## Run

# COMMAND ----------

runs = []
for version in VERSIONS:
    runs += pipeline.run_batch(doc_list, version, ENDPOINT, client=client)

display(pd.DataFrame(pipeline.summarize(runs)))

# COMMAND ----------

# MAGIC %md
# MAGIC ## Quotes that failed verification
# MAGIC Read these closely: each is a quote the model presented as
# MAGIC verbatim that isn't in the source.

# COMMAND ----------

failed = [
    {"doc_id": r["doc_id"], "prompt_version": r["prompt_version"], **c}
    for r in runs
    for c in (r.get("quote_checks") or [])
    if c["status"] not in ("exact", "near")
]
display(pd.DataFrame(failed) if failed else pd.DataFrame([{"note": "all quotes verified"}]))

# COMMAND ----------

# MAGIC %md
# MAGIC ## Read one signal in full

# COMMAND ----------

import json

example = next(r for r in runs if r.get("signal"))
print(example["doc_id"], example["prompt_version"])
print(json.dumps(example["signal"], indent=2, ensure_ascii=False))
