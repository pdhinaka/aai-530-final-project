"""Parse model output and check it against the signal schema."""

import json
import re

from signals.data import load_schema


def validate_signal(obj, schema=None):
    """Check required fields and enum values; return a list of problems."""
    schema = schema or load_schema()
    problems = []
    if not isinstance(obj, dict):
        return ["output is not a JSON object"]
    for field in schema["required"]:
        if field not in obj:
            problems.append(f"missing {field}")
    for field, spec in schema["properties"].items():
        if field not in obj:
            continue
        value = obj[field]
        if "enum" in spec and value not in spec["enum"]:
            problems.append(f"{field}={value!r} not in {spec['enum']}")
        if spec.get("type") == "array":
            if not isinstance(value, list):
                problems.append(f"{field} is not a list")
            elif "enum" in spec.get("items", {}):
                allowed = spec["items"]["enum"]
                bad = [v for v in value if v not in allowed]
                if bad:
                    problems.append(f"{field} has invalid values {bad}")
    return problems


def parse_signal(raw, schema=None):
    """Return (signal, error). Tolerates code fences and leading prose."""
    text = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw.strip())
    start, end = text.find("{"), text.rfind("}")
    if start == -1 or end == -1:
        return None, "no JSON object found"
    try:
        obj = json.loads(text[start:end + 1])
    except json.JSONDecodeError as e:
        return None, f"invalid JSON: {e}"
    problems = validate_signal(obj, schema)
    return obj, "; ".join(problems) if problems else None
