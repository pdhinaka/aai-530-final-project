# Databricks notebook source
# MAGIC %md
# MAGIC # 02 · Score the evaluation runs and build the weekly brief
# MAGIC Reads the committed evaluation runs listed in `eval/eval_run_ids.json`,
# MAGIC scores them against `eval/labels_final.csv`, and writes:
# MAGIC
# MAGIC - `eval/results_eval.csv`: one row per configuration
# MAGIC - `eval/results_eval_per_doc.csv`: one row per document and configuration
# MAGIC - `docs/examples/weekly_brief_v3_70b.md`: the weekly brief from V3 on 70B
# MAGIC
# MAGIC No model calls. Runs in Databricks or locally with
# MAGIC `python notebooks/02_score_and_brief.py`.

# COMMAND ----------

import csv
import os
import sys
from pathlib import Path

try:
    notebook_path = (
        dbutils.notebook.entry_point.getDbutils()
        .notebook().getContext().notebookPath().get()
    )
    ROOT = Path("/Workspace" + notebook_path).parents[1]
except NameError:
    ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from signals import pipeline, scoring
from signals.brief import build_brief
from signals.data import load_labels

gold = load_labels()
run_ids = scoring.load_eval_run_ids()
configs = {
    name: pipeline.load_runs(f"{run_id}.jsonl")
    for name, run_id in run_ids.items()
}

# COMMAND ----------

# MAGIC %md
# MAGIC ## Results by configuration

# COMMAND ----------

summary = []
for name, records in configs.items():
    s = scoring.score_config(records, gold)
    summary.append({
        "config": name,
        "valid_output": f"{s['valid']}/{s['n']}",
        "category_correct": f"{s['category_correct']}/{s['n']}",
        "relevance_exact": f"{s['relevance_exact']}/{s['n']}",
        "quotes_verified": f"{s['quotes_verified']}/{s['quotes']}",
        "mean_input_tokens": round(s["mean_input_tokens"]),
        "mean_output_tokens": round(s["mean_output_tokens"]),
        "mean_latency_s": round(s["mean_latency_s"], 1),
    })
same, changed = scoring.consistency(configs["v3-70B"],
                                    configs["v3-70B-repeat"])
for row in summary:
    print(row)
print(f"Consistency (v3-70B vs repeat): {same}/11 same; changed: {changed}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Per-document results

# COMMAND ----------

per_doc = []
for name, records in configs.items():
    for r in records:
        s = r.get("signal") or {}
        checks = r.get("quote_checks") or []
        per_doc.append({
            "config": name,
            "doc_id": r["doc_id"],
            "valid": scoring.is_valid(r),
            "gold_category": gold[r["doc_id"]]["category_label"],
            "category": s.get("category"),
            "gold_relevance": gold[r["doc_id"]]["relevance_label"],
            "relevance": s.get("relevance"),
            "quotes_verified": sum(c["status"] in scoring.VERIFIED
                                   for c in checks),
            "quotes": len(checks),
        })


def write_csv(path, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        # lineterminator keeps LF; csv's default is CRLF
        writer = csv.DictWriter(
            f, fieldnames=list(rows[0]), lineterminator="\n"
        )
        writer.writeheader()
        writer.writerows(rows)


write_csv(ROOT / "eval" / "results_eval.csv", summary)
write_csv(ROOT / "eval" / "results_eval_per_doc.csv", per_doc)

# COMMAND ----------

# MAGIC %md
# MAGIC ## Weekly brief (V3 on Llama 3.3 70B)

# COMMAND ----------

brief = build_brief(configs["v3-70B"],
                    f"V3 on Llama 3.3 70B, run {run_ids['v3-70B']}")
out = ROOT / "docs" / "examples" / "weekly_brief_v3_70b.md"
os.makedirs(out.parent, exist_ok=True)
out.write_text(brief, encoding="utf-8")
print(brief)
