"""Direct Ollama HTTP client.

Replaces llama_index for the one thing this pipeline used it for: send one
prompt to a local model, read the reply back.

Why it had to go. A debug run posted the same prompt and the same schema two
ways. Through llama_index's Ollama.complete() the reply was 2,846 characters
of Markdown prose that invented an entire decision row -- "Unit id: 101 -
Severe Malaria (Children < 5 years)" -- which does not exist in the corpus.
Posted straight to /api/chat with format=RESPONSE_SCHEMA, the same model
returned 351 characters of valid JSON in 111 tokens with done_reason "stop".
The wrapper was not passing the schema through, and was not disabling Qwen3's
thinking block, so every generation in the recorded runs was unconstrained
prose that then failed to parse.

A second finding from the same run: with format="json" instead of a schema and
no explicit think flag, the model spent all 768 output tokens thinking and
returned an empty string with done_reason "length". Thinking must be turned off
explicitly, not left to the wrapper's defaults.

Only the standard library is used, so this file has no requirements of its own.
"""

import json
import re
import time
import urllib.error
import urllib.request

OLLAMA_HOST = "http://127.0.0.1:11434"


class GenerationError(RuntimeError):
    """Anything that stopped the model producing a reply."""


class OllamaClient:
    """One chat call per prompt, schema-constrained."""

    def __init__(
        self,
        model,
        context_window,
        temperature=0.0,
        max_output_tokens=768,
        schema=None,
        thinking=False,
        timeout=600.0,
        host=OLLAMA_HOST,
    ):
        self.model = model
        self.context_window = context_window
        self.temperature = temperature
        self.max_output_tokens = max_output_tokens
        self.schema = schema
        self.thinking = thinking
        self.timeout = timeout
        self.host = host.rstrip("/")

        # Diagnostics the caller records on each row. "length" means the reply
        # was cut off by num_predict; "stop" means the model finished.
        self.last_done_reason = None
        self.last_eval_count = None

    def _body(self, prompt):
        body = {
            "model": self.model,
            "stream": False,
            "messages": [{"role": "user", "content": prompt}],
            "options": {
                "temperature": self.temperature,
                "num_predict": self.max_output_tokens,
                "num_ctx": self.context_window,
            },
        }
        if self.schema is not None:
            body["format"] = self.schema
        if self.thinking is not None:
            body["think"] = bool(self.thinking)
        return body

    def generate(self, prompt):
        """Return (text, elapsed_seconds). Raises GenerationError."""
        request = urllib.request.Request(
            f"{self.host}/api/chat",
            data=json.dumps(self._body(prompt)).encode("utf-8"),
            headers={"Content-Type": "application/json"},
        )

        start = time.monotonic()
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                payload = json.loads(response.read())
        except urllib.error.HTTPError as error:
            detail = error.read().decode("utf-8", "replace")
            raise GenerationError(f"Ollama HTTP {error.code}: {detail}") from error
        except urllib.error.URLError as error:
            raise GenerationError(
                f"Ollama unreachable at {self.host}: {error}"
            ) from error

        elapsed = time.monotonic() - start

        if "error" in payload:
            raise GenerationError(str(payload["error"]))

        message = payload.get("message") or {}
        text = message.get("content") or ""

        self.last_done_reason = payload.get("done_reason")
        self.last_eval_count = payload.get("eval_count")

        return text, elapsed


class GroqClient:
    """Groq OpenAI-compatible chat client, same interface as OllamaClient.

    The experiment only needs generate() -> (text, elapsed) plus the two
    diagnostics it records on each row, so the clients are interchangeable at
    the call site. The API key is read from the environment, never stored in
    config.py or a result file.
    """

    def __init__(
        self,
        model,
        context_window,
        temperature=0.0,
        max_output_tokens=1600,
        schema=None,
        api_key=None,
        base="https://api.groq.com/openai/v1",
        timeout=600.0,
    ):
        self.model = model
        self.context_window = context_window
        self.temperature = temperature
        self.max_output_tokens = max_output_tokens
        self.schema = schema
        self.base = base.rstrip("/")
        self.timeout = timeout
        self.max_rate_retries = 8

        if not api_key:
            raise GenerationError(
                "GROQ_API_KEY is not set. Export it before running the Groq arm."
            )
        self._api_key = api_key

        self.last_done_reason = None
        self.last_eval_count = None

    def _body(self, prompt):
        body = {
            "model": self.model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": self.temperature,
            "max_completion_tokens": self.max_output_tokens,
        }
        if getattr(self, "_json_object_fallback", False):
            if self.schema is not None:
                body["response_format"] = {"type": "json_object"}
        elif self.schema is not None:
            # No `strict` flag: RESPONSE_SCHEMA allows eligibility: null,
            # which strict structured-output modes reject.
            body["response_format"] = {
                "type": "json_schema",
                "json_schema": {
                    "name": "chew_decision",
                    "schema": self.schema,
                },
            }
        return body

    def _rate_limit_delay(self, error, detail, attempt):
        """Groq tells us exactly when the TPM window frees up; use that
        hint first, then fall back to capped exponential backoff. Transport
        backoff here is separate from the experiment's one identical retry.
        """
        hint = error.headers.get("Retry-After") if error.headers else None
        if hint:
            try:
                return min(float(hint) + 1.0, 60.0)
            except ValueError:
                pass
        match = re.search(r"try again in\s+([\d.]+)\s*s", detail, re.I)
        if match:
            return min(float(match.group(1)) + 1.0, 60.0)
        return min(2.0 ** (attempt + 1), 60.0)

    def generate(self, prompt):
        """Return (text, elapsed_seconds). Raises GenerationError.

        HTTP 429 is retried at the transport layer with backoff. The
        experiment's parser and its single identical retry are untouched.
        """
        for attempt in range(self.max_rate_retries + 1):
            request = urllib.request.Request(
                f"{self.base}/chat/completions",
                data=json.dumps(self._body(prompt)).encode("utf-8"),
                headers={
                    "Content-Type": "application/json",
                    "Authorization": f"Bearer {self._api_key}",
                    # Cloudflare's bot check rejects Python-urllib's default
                    # fingerprint with a bare 403 "error code: 1010".
                    "User-Agent": "chew-rag/1.0 (OpenAI-compatible client)",
                    "Accept": "application/json",
                },
            )
            start = time.monotonic()
            try:
                with urllib.request.urlopen(request, timeout=self.timeout) as response:
                    payload = json.loads(response.read())
                break
            except urllib.error.HTTPError as error:
                detail = error.read().decode("utf-8", "replace")
                if error.code == 429 and attempt < self.max_rate_retries:
                    delay = self._rate_limit_delay(error, detail, attempt)
                    time.sleep(delay)
                    continue
                # Some Groq models reject a named schema but accept JSON mode.
                # One retry keeps the run alive; the experiment's own parser and
                # retry rules still apply unchanged.
                if error.code == 400 and self.schema is not None and not getattr(
                    self, "_json_object_fallback", False
                ):
                    self._json_object_fallback = True
                    return self.generate(prompt)
                if error.code in (401, 403):
                    raise GenerationError(
                        f"Groq HTTP {error.code}: {detail} "
                        "(check GROQ_API_KEY, and remember Cloudflare may block the "
                        "server's region/IP independently of the key)"
                    ) from error
                raise GenerationError(f"Groq HTTP {error.code}: {detail}") from error
            except urllib.error.URLError as error:
                raise GenerationError(f"Groq unreachable at {self.base}: {error}") from error
        else:
            raise GenerationError(
                f"Groq rate limit persisted after {self.max_rate_retries} retries."
            )

        elapsed = time.monotonic() - start
        choices = payload.get("choices") or []
        if not choices:
            raise GenerationError(str(payload.get("error") or "Groq returned no choices"))

        choice = choices[0]
        self.last_done_reason = choice.get("finish_reason")
        usage = payload.get("usage") or {}
        self.last_eval_count = usage.get("completion_tokens")

        return choice.get("message", {}).get("content") or "", elapsed

        elapsed = time.monotonic() - start

        choices = payload.get("choices") or []
        if not choices:
            raise GenerationError(str(payload.get("error") or "Groq returned no choices"))

        choice = choices[0]
        self.last_done_reason = choice.get("finish_reason")
        usage = payload.get("usage") or {}
        self.last_eval_count = usage.get("completion_tokens")

        return choice.get("message", {}).get("content") or "", elapsed
