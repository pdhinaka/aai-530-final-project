# 0004 Llama models on Databricks instead of the Anthropic API

- Date: 2026-11-22
- Status: accepted
- Decided by: Lashana Narayan (stage 1 owner)

## Context

The proposal and the skeleton assumed the Anthropic API
(`ANTHROPIC_API_KEY`). The team has the USD Databricks workspace, whose
Foundation Model API serving endpoints do not include Claude models. Paying
for separate API keys was not planned.

## Options considered

1. Anthropic API with personal keys.
2. Databricks Foundation Model APIs with open-weight models already
   available in the workspace.

## Decision

Option 2. The main model is `databricks-meta-llama-3-3-70b-instruct`. The
comparison model is `databricks-meta-llama-3-1-8b-instruct`, running the
final prompt. Both are in the same model family, so differences reflect
model size, which supports the course outcomes on hosted versus
open-weight models and on cost and latency. Calls use the OpenAI-compatible
client from the Databricks SDK, so no key is stored in code. V2 and V3
enforce the JSON schema through `response_format`. Temperature is 0.

## Consequences

- `pyproject.toml` depends on `databricks-sdk[openai]`, `openai` and
  `httpx` instead of `anthropic`.
- `.env.example` lists `DATABRICKS_HOST` and `DATABRICKS_TOKEN` for local
  runs. Notebooks in the workspace authenticate automatically.
- Running the pipeline requires Databricks workspace access.
