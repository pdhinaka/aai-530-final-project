"""Streamlit demo: document to strategic signal to weekly brief.

Run from the repository root with `streamlit run app/streamlit_app.py`.
"""

import json
import sys
from pathlib import Path

# Streamlit Cloud runs the script without installing the package.
ROOT_DIR = str(Path(__file__).resolve().parents[1])
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

import backends
import streamlit as st

from signals.data import (
    doc_ids,
    load_document,
    load_manifest,
    load_org_profile,
)

st.set_page_config(page_title="Cascadia signals demo", layout="wide")

MODEL_LABELS = {v: k for k, v in backends.MODELS.items()}
UNAUDITED = ("Token counts and latency are reported by the serving "
             "endpoint or measured at the client; they are unaudited.")


@st.cache_data
def manifest_titles():
    return {r["doc_id"]: r["title"] for r in load_manifest()}


@st.cache_data
def dev_ids():
    return doc_ids("dev")


@st.cache_data
def runs():
    return backends.list_runs()


def model_label(endpoint):
    return MODEL_LABELS.get(endpoint, endpoint)


def source_line(record):
    source = record["source"]
    if source == backends.SOURCE_LIVE:
        return "Source: live call to Databricks, just now."
    if source == backends.SOURCE_CACHE:
        return (f"Source: call cache. The live call was made at "
                f"{record['timestamp_utc'][:19]} UTC; this is its saved "
                "output, not a new call.")
    return (f"Source: recorded run {record['run_id']} "
            f"({record['timestamp_utc'][:10]}). Not a live call.")


def show_schema(record):
    if record.get("api_error"):
        st.error(f"API error: {record['api_error']}")
    elif record.get("parse_error"):
        st.error(f"Schema check failed: {record['parse_error']}")
    else:
        st.success("Schema check passed: valid JSON, all required "
                   "fields, allowed values only.")


def show_quotes(record):
    checks = record.get("quote_checks") or []
    if not checks:
        st.warning("No evidence quotes to verify. The brief holds this "
                   "signal for analyst review.")
        return
    claims = [e.get("claim", "") if isinstance(e, dict) else ""
              for e in (record.get("signal") or {}).get("evidence", [])]
    rows = [
        {"status": c["status"], "score": c.get("score"),
         "claim": claims[i] if i < len(claims) else "",
         "quote": c["quote"]}
        for i, c in enumerate(checks)
    ]
    st.dataframe(rows, hide_index=True)
    held = [c for c in checks if c["status"] not in ("exact", "near")]
    if held:
        st.warning(f"{len(held)} quote(s) not found in the source, so the "
                   "brief holds this signal for analyst review.")


def show_signal(signal):
    cols = st.columns(3)
    cols[0].metric("Category", signal.get("category", ""))
    cols[1].metric("Relevance", signal.get("relevance", ""))
    cols[2].metric("Opportunity or risk",
                   signal.get("opportunity_or_risk", ""))
    st.markdown(f"**Summary.** {signal.get('summary', '')}")
    st.markdown(f"**Why it matters.** "
                f"{signal.get('relevance_rationale', '')}")
    st.markdown(f"**Business impact.** {signal.get('business_impact', '')}")
    st.markdown("**Affected products.** "
                + ", ".join(signal.get("affected_products") or []))
    st.markdown("**Monitor next.**")
    for item in signal.get("monitor_next") or []:
        st.markdown(f"- {item}")


def show_record(record, title):
    st.info(source_line(record))
    left, right = st.columns([3, 2])
    with left:
        st.subheader("Signal")
        if record.get("signal"):
            show_signal(record["signal"])
        else:
            st.write("No JSON object could be read from the output.")
    with right:
        st.subheader("Checks")
        show_schema(record)
        st.markdown("**Evidence quotes, checked against the source**")
        show_quotes(record)
        st.markdown("**Call**")
        cols = st.columns(3)
        cols[0].metric("Input tokens", record.get("input_tokens"))
        cols[1].metric("Output tokens", record.get("output_tokens"))
        cols[2].metric("Latency (s)", record.get("latency_s"))
        st.caption(f"Model reported: {record.get('model_reported')}; "
                   f"finish reason: {record.get('finish_reason')}. "
                   + UNAUDITED)
    with st.expander("Raw model output"):
        st.code(record.get("raw", ""), language="json")
    if record.get("signal") and not record.get("parse_error"):
        with st.expander("As it would appear in the weekly brief"):
            rec = {**record, "title": title}
            st.markdown(backends.brief_markdown([rec], "this result"))


def analyze_tab(live):
    choice = st.radio("Document", ["Dev document", "Paste text"],
                      horizontal=True)
    titles = manifest_titles()
    if choice == "Dev document":
        doc_id = st.selectbox(
            "Dev document", dev_ids(),
            format_func=lambda d: f"{d}: {titles[d]}",
        )
        title = titles[doc_id]
        document = load_document(doc_id)
    else:
        doc_id = backends.PASTED_ID
        title = st.text_input("Title (used in the brief)")
        document = st.text_area("Document text", height=200)
    cols = st.columns(2)
    version = cols[0].selectbox("Prompt version", backends.VERSIONS,
                                index=backends.VERSIONS.index("v3"))
    model = backends.MODELS[cols[1].selectbox("Model",
                                              list(backends.MODELS))]
    with st.expander("Source text"):
        st.text_area("Source", document, height=300, disabled=True,
                     label_visibility="collapsed")

    request = (doc_id, title, version, model, document)
    if st.button("Run", type="primary"):
        st.session_state.pop("result", None)
        if not document.strip() or not title.strip():
            st.error("Enter a title and the document text.")
            return
        factory = backends.make_client if live else None
        try:
            with st.spinner(f"Calling {model_label(model)}..."):
                record = backends.analyze(document, doc_id, title, version,
                                          model, client_factory=factory)
        except backends.NotCachedError:
            record = backends.recorded_record(doc_id, version, model)
            if record is None:
                st.warning("Offline, and this request is neither in the "
                           "call cache nor in a recorded run.")
                return
        except Exception as e:  # noqa: BLE001
            st.error(f"Live call failed: {type(e).__name__}: {e}")
            record = backends.recorded_record(doc_id, version, model)
            if record is None:
                return
            st.warning("Showing the recorded run for this document "
                       "instead.")
        st.session_state["result"] = (request, record)
    saved = st.session_state.get("result")
    if saved and saved[0] == request:
        show_record(saved[1], title)


def compare_prompts():
    st.subheader("How the prompt and schema shape the output")
    titles = manifest_titles()
    doc_id = st.selectbox("Dev document", dev_ids(), key="cmp_doc",
                          format_func=lambda d: f"{d}: {titles[d]}")
    cols = st.columns(2)
    for col, version in zip(cols, ("v1", "v3")):
        record = backends.recorded_record(doc_id, version,
                                          backends.MODELS["Llama 3.3 70B"])
        with col:
            st.markdown(f"**{version.upper()} on Llama 3.3 70B**")
            if record is None:
                st.write("No recorded run.")
                continue
            st.caption(f"Recorded run {record['run_id']}; schema enforced: "
                       f"{record['schema_enforced']}")
            show_schema(record)
            if version == "v1":
                st.code(record["raw"], language="markdown")
            else:
                st.code(json.dumps(record["signal"], indent=2),
                        language="json")
            statuses = [c["status"] for c in record.get("quote_checks")
                        or []]
            st.write("Quote checks: " + (", ".join(statuses) or "none"))


def compare_models():
    st.subheader("Models: hosted 70B, hosted 8B, local 9B")
    st.markdown("**Evaluation set, 11 documents, recorded runs** "
                "(`eval/results_eval.csv`)")
    st.dataframe(backends.load_results(), hide_index=True)
    st.markdown("**One dev document, MKT01** (`eval/smoke/` and the call "
                "cache)")
    rows = [
        {"source": "smoke test", "backend": r["backend"],
         "model": r["model"], "schema_valid": r["schema_valid"],
         "quotes": ", ".join(r["quotes"]),
         "input_tokens": r["input_tokens"],
         "output_tokens": r["output_tokens"], "latency_s": r["latency_s"],
         "note": r["parse_error"] or ""}
        for r in backends.load_smoke()
    ]
    for r in backends.load_cache():
        if r["doc_id"] != "MKT01" or r["prompt_version"] != "v3":
            continue
        rows.append({
            "source": "call cache", "backend": r["key"]["backend"],
            "model": r["endpoint"], "schema_valid": r["parse_error"] is None,
            "quotes": ", ".join(c["status"] for c in r["quote_checks"]),
            "input_tokens": r["input_tokens"],
            "output_tokens": r["output_tokens"],
            "latency_s": r["latency_s"], "note": "",
        })
    st.dataframe(rows, hide_index=True)
    st.caption(UNAUDITED + " The local model ran through Ollama on an "
               "Apple M4 Pro; with thinking on, its reported input tokens "
               "include the thinking text. One document is an "
               "illustration, not an evaluation.")


def brief_tab():
    options = {}
    for r in runs():
        options[f"Recorded run {r['run_id']} ({r['prompt_version']}, "
                f"{model_label(r['endpoint'])}, {r['split']}, "
                f"{r['n']} documents)"] = ("run", r["run_id"])
    for label, endpoint in backends.MODELS.items():
        options[f"Call cache: V3 on {label}, dev documents"] = (
            "cache", endpoint)
    labels = list(options)
    default = labels.index(
        f"Call cache: V3 on {next(iter(backends.MODELS))}, dev documents")
    picked = st.selectbox("Source of the brief", labels, index=default)
    kind, value = options[picked]
    if kind == "run":
        records = backends.load_run(value)
        source = f"recorded run {value}"
        st.info(f"Recorded run {value}. Not a live call.")
    else:
        records = [r for r in backends.load_cache()
                   if r["endpoint"] == value and r["prompt_version"] == "v3"]
        source = f"call cache, V3 on {model_label(value)}"
        st.info("Saved outputs of earlier live calls from the call cache.")
        if not records:
            st.warning("The call cache has no records for this model.")
            return
    st.markdown(backends.brief_markdown(records, source))


def main():
    st.title("Cascadia strategic signals")
    st.caption("For a Cascadia Clinical Decisions strategy analyst: turn a "
               "healthcare market document into a structured signal with "
               "verified evidence, then into a weekly brief.")
    with st.expander("Organization profile the prompt uses"):
        st.markdown(load_org_profile())

    has_creds = backends.credentials_configured()
    with st.sidebar:
        st.header("Backend")
        if has_creds:
            live = st.toggle("Allow live Databricks calls", value=True)
            st.caption("A request already in the call cache is served "
                       "from it with no call.")
        else:
            live = False
            st.warning("Offline mode: this copy has no Databricks "
                       "sign-in, so it shows saved results from earlier "
                       "live calls and recorded runs. Live calls need a "
                       "Databricks sign-in (see the README).")
    if not live:
        st.warning("Offline: results come from the call cache or from "
                   "recorded runs, never from a live call.")

    analyze, compare, brief = st.tabs(["Analyze", "Compare", "Brief"])
    with analyze:
        analyze_tab(live)
    with compare:
        compare_prompts()
        st.divider()
        compare_models()
    with brief:
        brief_tab()


main()
