"""Shared parsing for the model's JSON replies.

Kept in one place because the experiment annotates each record at write
time and the exporter reads the records back; both must agree exactly on
what counts as a parsed response.
"""

import json
import re


def parse_json_response(text):
    """Pull a JSON object out of the model's reply, tolerating fences.

    qwen2.5 wraps its JSON in ```json fences and occasionally adds a
    sentence before it, despite being told not to. Both are recoverable,
    so neither is treated as a failure.
    """
    if not text:
        return None

    cleaned = re.sub(r"```(?:json)?", "", str(text).strip()).strip()

    start = cleaned.find("{")
    end = cleaned.rfind("}")
    if start == -1 or end == -1 or end < start:
        return None

    try:
        data = json.loads(cleaned[start:end + 1])
    except json.JSONDecodeError:
        return None

    return data if isinstance(data, dict) else None
