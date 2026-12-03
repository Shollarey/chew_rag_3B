"""Print the raw reply from one vignette, three ways.

Question it answers: is the model refusing to emit JSON, or is the
llama_index wrapper failing to pass `format` through as a schema? Same
prompt, same model, one call through llama_index and one straight to
Ollama's HTTP API.
"""

import json
import urllib.request

import pandas as pd
from llama_index.llms.ollama import Ollama

import config
from prompts import RESPONSE_SCHEMA, SYSTEM_PROMPT, build_prompt

frame = pd.read_excel(config.VIGNETTES_FILE)
vignette = str(frame.iloc[0]["vignette"]).split("Return JSON only")[0].strip()
prompt = f"{SYSTEM_PROMPT.strip()}\n\n{build_prompt(vignette=vignette).strip()}"

print(f"model:  {config.LLM_MODEL}")
print(f"num_ctx:{config.LLM_CONTEXT_WINDOW}")
print(f"prompt: {len(prompt)} chars, ~{len(prompt) // 4} tokens")

# ---------- 1. exactly what experiment.py does ----------
llm_kwargs = {
    "model": config.LLM_MODEL,
    "request_timeout": config.LLM_REQUEST_TIMEOUT,
    "context_window": config.LLM_CONTEXT_WINDOW,
    "temperature": config.LLM_TEMPERATURE,
    "additional_kwargs": {
        "num_predict": config.LLM_MAX_OUTPUT_TOKENS,
        "format": RESPONSE_SCHEMA,
    },
}
if config.LLM_THINKING is not None:
    llm_kwargs["thinking"] = config.LLM_THINKING

raw = str(Ollama(**llm_kwargs).complete(prompt))
print("\n" + "=" * 62)
print("1. llama_index complete()")
print("=" * 62)
print(f"length: {len(raw)} chars")
print(repr(raw[:1500]))

# ---------- 2. raw HTTP, schema as format ----------
def post(path, body):
    request = urllib.request.Request(
        f"http://127.0.0.1:11434{path}",
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(request, timeout=config.LLM_REQUEST_TIMEOUT) as response:
        return json.loads(response.read())

base = {
    "model": config.LLM_MODEL,
    "stream": False,
    "options": {
        "temperature": 0.0,
        "num_predict": config.LLM_MAX_OUTPUT_TOKENS,
        "num_ctx": config.LLM_CONTEXT_WINDOW,
    },
}

chat_body = dict(base)
chat_body["messages"] = [{"role": "user", "content": prompt}]
chat_body["format"] = RESPONSE_SCHEMA
chat_body["think"] = False

payload = post("/api/chat", chat_body)
content = payload.get("message", {}).get("content", "")

print("\n" + "=" * 62)
print("2. raw POST /api/chat, format = RESPONSE_SCHEMA")
print("=" * 62)
print(f"length: {len(content)} chars")
print(repr(content[:1500]))
print(f"done_reason: {payload.get('done_reason')}")
print(f"eval_count:  {payload.get('eval_count')}")

# ---------- 3. same, but format='json' only ----------
json_body = dict(base)
json_body["messages"] = [{"role": "user", "content": prompt}]
json_body["format"] = "json"

payload_json = post("/api/chat", json_body)
content_json = payload_json.get("message", {}).get("content", "")

print("\n" + "=" * 62)
print("3. raw POST /api/chat, format = 'json'")
print("=" * 62)
print(f"length: {len(content_json)} chars")
print(repr(content_json[:1500]))
print(f"done_reason: {payload_json.get('done_reason')}")
print(f"eval_count:  {payload_json.get('eval_count')}")