"""Databricks Foundation Model API client and a single chat call."""

import time

ENDPOINT_MAIN = "databricks-meta-llama-3-3-70b-instruct"
ENDPOINT_SMALL = "databricks-meta-llama-3-1-8b-instruct"


def get_client():
    """OpenAI-compatible client for Databricks serving endpoints.

    Authentication comes from the Databricks notebook context, or locally
    from DATABRICKS_HOST and DATABRICKS_TOKEN (or a CLI profile).
    """
    from databricks.sdk import WorkspaceClient

    try:
        from dotenv import load_dotenv
        load_dotenv()
    except ImportError:
        pass
    return WorkspaceClient().serving_endpoints.get_open_ai_client()


def call_model(client, endpoint, messages, schema=None, temperature=0.0,
               max_tokens=2500):
    """Call one endpoint. If schema is given, enforce it as the output
    format."""
    kwargs = {
        "model": endpoint,
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens,
    }
    if schema is not None:
        kwargs["response_format"] = {
            "type": "json_schema",
            "json_schema": {
                "name": "strategic_signal", "schema": schema, "strict": True,
            },
        }
    start = time.perf_counter()
    resp = client.chat.completions.create(**kwargs)
    latency = time.perf_counter() - start
    usage = resp.usage
    return {
        "raw": resp.choices[0].message.content or "",
        "finish_reason": resp.choices[0].finish_reason,
        "model_reported": resp.model,
        "input_tokens": getattr(usage, "prompt_tokens", None),
        "output_tokens": getattr(usage, "completion_tokens", None),
        "latency_s": round(latency, 2),
    }
