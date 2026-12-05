"""Run the baseline and RAG arms over the clinical vignettes.

Generation goes through llm_client.OllamaClient, which posts to Ollama's
/api/chat with the response schema as `format` and Qwen3's thinking block
explicitly disabled.

That change was forced by a measurement. The same prompt and schema sent
through llama_index's Ollama.complete() came back as 2,846 characters of
Markdown prose that invented a decision row ("Unit id: 101 - Severe Malaria"),
while a direct /api/chat call returned 351 characters of valid JSON in 111
tokens. Every generation in the earlier runs was unconstrained prose that
could never have parsed, and the "not valid JSON" warnings were the symptom of
a wrapper, not of the model.

Also recorded now: stop_reason. "length" means the reply hit num_predict and
was cut off; "stop" means the model finished on its own. Without that field a
truncated reply and a complete one look identical in the results file.
"""

import json
import os
import urllib.request
import uuid
from pathlib import Path
from datetime import datetime

import pandas as pd

import config
from context_assembly import assemble_context, estimate_tokens
from llm_client import GenerationError, GroqClient, OllamaClient
from prompts import RESPONSE_SCHEMA, SYSTEM_PROMPT, build_prompt
from query_expansion import expand_queries
from responses import check_evidence, looks_truncated, parse_json_response
from retrieval import get_retriever
from tokens import counter_name


# --------------------------------------------------
# ENVIRONMENT
# --------------------------------------------------

def load_dotenv_file():
    """Load KEY=VALUE lines from the project .env without extra packages.

    Existing process variables win: an exported GROQ_API_KEY still overrides
    the file, which is useful on a shared server. Missing file is fine for the
    local Ollama presets. Only ugly-looking lines are parsed; comments and
    blank lines are ignored.
    """
    path = Path(__file__).resolve().parent / ".env"
    if not path.exists():
        return

    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


load_dotenv_file()


# --------------------------------------------------
# PREFLIGHT
# --------------------------------------------------

def require_ollama():
    """Fail fast rather than making 2 x N doomed generation calls.

    Ollama answering "timed out waiting for server to start" or not being
    started at all used to surface only inside generate_response, once per
    arm per vignette -- and the run still wrote a full results file of
    failures that looked like a finished experiment.
    """
    url = "http://127.0.0.1:11434/api/tags"

    try:
        with urllib.request.urlopen(url, timeout=5) as response:
            payload = json.loads(response.read())
    except Exception as error:
        raise SystemExit(
            f"Ollama is not reachable on 127.0.0.1:11434 ({error}).\n"
            "Start the Ollama app, or run 'ollama serve' in its own window,\n"
            "then run this again."
        )

    names = [model.get("name", "") for model in payload.get("models", [])]

    if not any(name.startswith(config.LLM_MODEL) for name in names):
        pulled = ", ".join(filter(None, names)) or "none"
        raise SystemExit(
            f"{config.LLM_MODEL} is not pulled (available: {pulled}).\n"
            f"Run:  ollama pull {config.LLM_MODEL}"
        )


def require_groq(client):
    """One small call before the run, so a blocked key or region costs one
    call instead of 64. Access failures here are environmental, not schema bugs.
    """
    try:
        client.generate("Reply with the single word: ok")
    except GenerationError as error:
        raise SystemExit(
            f"Groq preflight failed: {error}\n"
            "403/1010 means Cloudflare rejected the server's region or IP,\n"
            "not that the key is malformed. Retry from an allowed network."
        ) from error

# --------------------------------------------------
# INPUT
# --------------------------------------------------

def load_vignettes():
    if not config.VIGNETTES_FILE.exists():
        raise FileNotFoundError(
            f"Vignette file not found: {config.VIGNETTES_FILE}\n"
            "Place your Excel file at data/vignettes.xlsx."
        )

    frame = pd.read_excel(config.VIGNETTES_FILE)

    required = {"vignette_id", "vignette"}
    missing = required - set(frame.columns)
    if missing:
        raise ValueError(f"Excel file is missing columns: {missing}")

    if frame["vignette_id"].isna().any():
        raise ValueError("Some vignettes have missing IDs.")
    if frame["vignette"].isna().any():
        raise ValueError("Some vignettes have missing clinical text.")

    # Five vignettes carry a leftover "Return JSON only, with exactly these
    # keys: condition, severity, red_flags, disposition, actions" block inside
    # the cell. It contradicts RESPONSE_SCHEMA, which `format` forces the model
    # to obey, so the model was receiving two output contracts at once. Strip
    # it here so the stored record is clean too, and fix the spreadsheet as
    # well -- this is a backstop, not the fix.
    frame["vignette"] = (
        frame["vignette"]
        .astype(str)
        .str.split("Return JSON only").str[0]
        .str.strip()
    )

    frame["vignette_id"] = frame["vignette_id"].astype(str).str.strip()
    frame["vignette"] = frame["vignette"].astype(str).str.strip()

    if frame["vignette_id"].duplicated().any():
        raise ValueError("Duplicate vignette IDs were found.")
    if (frame["vignette"] == "").any():
        raise ValueError("Some vignettes contain empty text.")

    return frame


# --------------------------------------------------
# CONTEXT ASSEMBLY
# --------------------------------------------------

def extract_retrieval_metadata(retrieved_units):
    """Structured provenance for the results file."""
    records = []

    for position, unit in enumerate(retrieved_units, start=1):
        record = unit.as_record()
        record["position"] = position
        records.append(record)

    return records


# --------------------------------------------------
# OUTPUT
# --------------------------------------------------

def save_result(record):
    with open(config.RESULT_FILE, "a", encoding="utf-8") as file:
        file.write(json.dumps(record, ensure_ascii=False, default=str) + "\n")


def load_completed_pairs():
    completed = set()

    if not config.RESULT_FILE.exists():
        return completed

    with open(config.RESULT_FILE, "r", encoding="utf-8") as file:
        for line in file:
            if not line.strip():
                continue
            try:
                record = json.loads(line)
                if record.get("success") is True and record.get("json_valid") is True:
                    completed.add((str(record["vignette_id"]), record["arm"]))
            except (json.JSONDecodeError, KeyError):
                continue

    return completed


# --------------------------------------------------
# GENERATION
# --------------------------------------------------

def generate_response(client, full_prompt, attempts=2):
    """Return (text, elapsed, parsed).

    A reply that will not parse is retried once before being recorded. With
    format constrained to RESPONSE_SCHEMA a failure here means truncation or a
    dead model, both of which are worth one more sample rather than a permanent
    [unparsed] row.

    Callers must unpack three values. If this signature changes again, both
    call sites in main() change with it -- the RAG arm once broke because it
    still expected two.
    """
    text, elapsed, parsed = None, 0.0, None

    for _ in range(attempts):
        text, elapsed = client.generate(full_prompt)
        parsed = parse_json_response(text)
        if parsed is not None:
            break

    return text, elapsed, parsed


# --------------------------------------------------
# MAIN
# --------------------------------------------------

def main():
    if config.LLM_PROVIDER == "ollama":
        require_ollama()

    config.RESULTS_DIRECTORY.mkdir(parents=True, exist_ok=True)

    run_id = str(uuid.uuid4())

    print("\nCHEW STANDING ORDERS - LLM EXPERIMENT")
    print("=" * 62)

    vignettes = load_vignettes()
    print(f"Vignettes loaded: {len(vignettes)}")

    completed = load_completed_pairs()
    print(f"Previously completed responses: {len(completed)}")

    if config.LLM_PROVIDER == "groq":
        print(f"\nConnecting to Groq model {config.LLM_MODEL}...")
        client = GroqClient(
            model=config.LLM_MODEL,
            context_window=config.LLM_CONTEXT_WINDOW,
            temperature=config.LLM_TEMPERATURE,
            max_output_tokens=config.LLM_MAX_OUTPUT_TOKENS,
            schema=RESPONSE_SCHEMA,
            api_key=os.environ.get("GROQ_API_KEY"),
            base=getattr(config, "GROQ_API_BASE", "https://api.groq.com/openai/v1"),
            timeout=config.LLM_REQUEST_TIMEOUT,
        )
        require_groq(client)
    else:
        print("\nConnecting to local model...")
        client = OllamaClient(
            model=config.LLM_MODEL,
            context_window=config.LLM_CONTEXT_WINDOW,
            temperature=config.LLM_TEMPERATURE,
            max_output_tokens=config.LLM_MAX_OUTPUT_TOKENS,
            schema=RESPONSE_SCHEMA,
            thinking=config.LLM_THINKING,
            timeout=config.LLM_REQUEST_TIMEOUT,
        )

    print("Loading hybrid retriever (embedder, BM25, reranker)...")
    retriever = get_retriever()

    model_settings = {
        "model": config.LLM_MODEL,
        "context_window": config.LLM_CONTEXT_WINDOW,
        "temperature": config.LLM_TEMPERATURE,
        "max_output_tokens": config.LLM_MAX_OUTPUT_TOKENS,
        "json_mode": "schema",
        "client": "groq /v1/chat/completions" if config.LLM_PROVIDER == "groq" else "ollama /api/chat",
    }

    retrieval_settings = {
        "retriever": "hybrid_rrf_rerank",
        "embed_model": config.EMBED_MODEL,
        "query_instruction": config.QUERY_INSTRUCTION,
        "similarity": "cosine (normalised dot product, exact)",
        "top_k": config.TOP_K,
        "candidate_k": config.CANDIDATE_K,
        "rrf_k": config.RRF_K,
        "rerank_model": config.RERANK_MODEL if config.RERANK_ENABLED else None,
        "rerank_mode": config.RERANK_MODE,
        "rerank_window": config.RERANK_WINDOW,
        "expand_open_conflicts": config.EXPAND_OPEN_CONFLICTS,
        "max_conflict_siblings": config.MAX_CONFLICT_SIBLINGS,
        "max_context_units": config.MAX_CONTEXT_UNITS,
        "demote_chapter_context": config.DEMOTE_CHAPTER_CONTEXT,
        "budget_aware_assembly": config.BUDGET_AWARE_ASSEMBLY,
        "require_eligibility": config.REQUIRE_ELIGIBILITY,
        "normalise_evidence_ids": config.NORMALISE_EVIDENCE_IDS,
        "assembly_budget_tokens": None,
        "parent_context_mode": config.PARENT_CONTEXT_MODE,
        "parent_context_max_chapters": config.PARENT_CONTEXT_MAX_CHAPTERS,
        "parent_context_max_tokens": config.PARENT_CONTEXT_MAX_TOKENS,
        "multi_query_enabled": config.MULTI_QUERY_ENABLED,
        "multi_query_max_queries": config.MULTI_QUERY_MAX_QUERIES,
        "mmr_enabled": config.MMR_ENABLED,
        "mmr_lambda": config.MMR_LAMBDA,
        "token_counter": counter_name(),
    }

    # Reserve for the model's own answer explicitly instead of shaving a
    # percentage off the window and hoping. The old 0.85 margin gave 3,481
    # tokens of prompt room and treated the reply as free.
    reserve_tokens = config.LLM_MAX_OUTPUT_TOKENS + config.ASSEMBLY_SAFETY_TOKENS
    budget_tokens = config.LLM_CONTEXT_WINDOW - reserve_tokens
    at_risk = 0

    print("\nStarting experiment...")
    print(f"Model:     {config.LLM_MODEL}")
    print(f"num_ctx:   {config.LLM_CONTEXT_WINDOW}")
    print(f"Prompt budget: {budget_tokens} tokens "
          f"({config.LLM_CONTEXT_WINDOW} window - {config.LLM_MAX_OUTPUT_TOKENS} reply "
          f"- {config.ASSEMBLY_SAFETY_TOKENS} slack)")
    print(f"Token counter: {counter_name()}")
    print(f"Top K:     {config.TOP_K}")
    print(f"Rerank:    {config.RERANK_MODE}")
    print(f"Parents:   {config.PARENT_CONTEXT_MODE}")
    print(f"Output:    {config.RESULT_FILE}")
    print("=" * 62)

    def prompt_size(full_prompt):
        estimate = estimate_tokens(full_prompt)
        risk = estimate > budget_tokens
        if risk:
            print(
                f"  WARNING: prompt is ~{estimate} tokens, above the "
                f"~{budget_tokens} budget. Ollama will truncate the front."
            )
        return estimate, risk

    def note_stop_reason(record):
        record["stop_reason"] = client.last_done_reason
        record["output_tokens"] = client.last_eval_count
        if client.last_done_reason == "length":
            print(
                "  WARNING: reply hit the output cap "
                f"({config.LLM_MAX_OUTPUT_TOKENS} tokens) and was cut off."
            )

    for position, row in enumerate(vignettes.itertuples(index=False), start=1):
        vignette_id = str(row.vignette_id)
        vignette_text = str(row.vignette)
        clinical_domain = getattr(row, "clinical_domain", None)

        print(f"\n[{position}/{len(vignettes)}] {vignette_id}")

        # ------------------------------------------
        # ARM A: BASELINE
        # ------------------------------------------

        if (vignette_id, "baseline") not in completed:
            print("  Generating baseline response...")

            user_prompt = build_prompt(vignette=vignette_text, context="")
            full_prompt = f"{SYSTEM_PROMPT.strip()}\n\n{user_prompt.strip()}"

            token_estimate, truncation_risk = prompt_size(full_prompt)
            if truncation_risk:
                at_risk += 1

            record = {
                "run_id": run_id,
                "timestamp": datetime.now().astimezone().isoformat(),
                "vignette_id": vignette_id,
                "clinical_domain": clinical_domain,
                "vignette": vignette_text,
                "arm": "baseline",
                "model_settings": model_settings,
                "retrieval_settings": None,
                "system_prompt": SYSTEM_PROMPT.strip(),
                "user_prompt": user_prompt,
                "full_prompt": full_prompt,
                "prompt_token_estimate": token_estimate,
                "prompt_truncation_risk": truncation_risk,
                "evidence_token_estimate": 0,
                "retrieved_passages": [],
                "response": None,
                "execution_time_seconds": None,
                "generation_success": False,
                "json_valid": False,
                "clinical_evaluation_complete": None,
                "success": False,
                "error": None,
            }

            try:
                response, elapsed, parsed = generate_response(client, full_prompt)
                record["response"] = response
                record["execution_time_seconds"] = elapsed
                record["generation_success"] = True
                record["parsed"] = parsed
                record["json_valid"] = parsed is not None
                record["clinical_evaluation_complete"] = None
                note_stop_reason(record)

                if parsed is None:
                    record["parse_error"] = (
                        "response truncated before the object closed"
                        if looks_truncated(response)
                        else "response is not valid JSON"
                    )
                    print(f"  WARNING: {record['parse_error']}.")

                # success now means "generated AND parsed". It used to mean only
                # "generated", which made every broken reply look finished and
                # caused re-runs to skip the rows that most needed regenerating.
                record["success"] = record["generation_success"] and record["json_valid"]

            except Exception as error:
                record["error"] = str(error)
                record["generation_success"] = False
                record["json_valid"] = False
                record["clinical_evaluation_complete"] = None
                print(f"  Baseline failed: {error}")

            # Saved outside the try/except so a failed baseline is still
            # written once, whatever went wrong.
            save_result(record)

            if record["success"]:
                completed.add((vignette_id, "baseline"))
        else:
            print("  Baseline already completed. Skipping.")

        if (vignette_id, "rag") in completed:
            print("  RAG already completed. Skipping.")
            continue

        # ------------------------------------------
        # RETRIEVAL
        # ------------------------------------------

        print("  Retrieving evidence...")

        try:
            retrieved = retriever.retrieve(vignette_text)

            # What is left of the window once the system prompt and the
            # vignette are in it. Counting only the context was the bug: the
            # passage block fits and the assembled prompt still overflows.
            available = None
            if config.BUDGET_AWARE_ASSEMBLY:
                available = (
                    budget_tokens
                    - estimate_tokens(SYSTEM_PROMPT)
                    - estimate_tokens(build_prompt(vignette=vignette_text))
                    - config.ASSEMBLY_SAFETY_TOKENS
                )
                retrieval_settings["assembly_budget_tokens"] = available

            query_variants = expand_queries(vignette_text)
            parents = [unit.unit_id for unit in retrieved
                       if getattr(unit, "is_parent_context", False)]

            reference_context, dropped = assemble_context(
                retrieved, budget_tokens=available
            )
            if dropped:
                print(
                    f"  Dropped {len(dropped)} passage(s) to stay inside the "
                    f"window: {', '.join(dropped)}"
                )

            passages = extract_retrieval_metadata(retrieved)
            for passage in passages:
                passage["dropped_for_budget"] = passage["unit_id"] in dropped

            evidence_tokens = estimate_tokens(reference_context)

            conflicts = sum(1 for unit in retrieved if unit.is_conflict_expansion)
            print(
                f"  Retrieved {len(retrieved)} units"
                + (f" ({conflicts} conflict siblings)" if conflicts else "")
            )

        except Exception as error:
            save_result({
                "run_id": run_id,
                "timestamp": datetime.now().astimezone().isoformat(),
                "vignette_id": vignette_id,
                "clinical_domain": clinical_domain,
                "vignette": vignette_text,
                "arm": "rag",
                "model_settings": model_settings,
                "retrieval_settings": retrieval_settings,
                "retrieved_passages": [],
                "response": None,
                "execution_time_seconds": None,
                "generation_success": False,
                "json_valid": False,
                "clinical_evaluation_complete": None,
                "success": False,
                "error": f"Retrieval failed: {error}",
            })
            print(f"  Retrieval failed: {error}")
            continue

        # ------------------------------------------
        # ARM B: RAG
        # ------------------------------------------

        print("  Generating RAG response...")

        user_prompt = build_prompt(vignette=vignette_text, context=reference_context)
        full_prompt = f"{SYSTEM_PROMPT.strip()}\n\n{user_prompt.strip()}"

        token_estimate, truncation_risk = prompt_size(full_prompt)
        if truncation_risk:
            at_risk += 1
            print(
                "  Consider lowering config.TOP_K so the evidence column fits "
                "the window."
            )

        record = {
            "run_id": run_id,
            "timestamp": datetime.now().astimezone().isoformat(),
            "vignette_id": vignette_id,
            "clinical_domain": clinical_domain,
            "vignette": vignette_text,
            "arm": "rag",
            "model_settings": model_settings,
            "retrieval_settings": retrieval_settings,
            "system_prompt": SYSTEM_PROMPT.strip(),
            "user_prompt": user_prompt,
            "full_prompt": full_prompt,
            "prompt_token_estimate": token_estimate,
            "prompt_truncation_risk": truncation_risk,
            "evidence_token_estimate": evidence_tokens,
            "passages_dropped_for_budget": dropped,
            "query_variants": query_variants,
            "parent_context_units": parents,
            "retrieved_passages": passages,
            "response": None,
            "execution_time_seconds": None,
            "generation_success": False,
            "json_valid": False,
            "clinical_evaluation_complete": None,
            "success": False,
            "error": None,
        }

        try:
            # Three values, because generate_response returns three. This was
            # unpacking two and raising ValueError on every single vignette
            # after the reply had already been generated and paid for.
            response, elapsed, parsed = generate_response(client, full_prompt)
            record["response"] = response
            record["execution_time_seconds"] = elapsed

            # Three separate facts, because they fail separately. A reply can
            # arrive intact and not be JSON; it can be valid JSON and still be
            # clinically wrong; and clinical scoring happens later, by a person
            # or a rubric, so it starts as None rather than being assumed true.
            record["generation_success"] = True
            record["parsed"] = parsed
            record["json_valid"] = parsed is not None
            record["clinical_evaluation_complete"] = None
            note_stop_reason(record)

            if not record["json_valid"]:
                record["parse_error"] = (
                    "response truncated before the object closed"
                    if looks_truncated(response)
                    else "response is not valid JSON"
                )
                print(f"  WARNING: {record['parse_error']}.")
            else:
                record["evidence_check"] = check_evidence(
                    record["parsed"],
                    [passage["unit_id"] for passage in passages],
                    normalise=config.NORMALISE_EVIDENCE_IDS,
                    corpus_unit_ids=retriever.ids,
                )
                resolved = record["evidence_check"]["resolved"]
                total = record["evidence_check"]["total"]
                if total and resolved < total:
                    print(f"  Evidence ids resolved: {resolved}/{total}.")

            # Same definition of success as the baseline arm. This used to be
            # generation alone, so a RAG row with unparseable JSON was recorded
            # as a success and skewed the completion counts.
            record["success"] = record["generation_success"] and record["json_valid"]
            print(f"  RAG done in {elapsed:.1f}s.")

        except Exception as error:
            record["error"] = str(error)
            record["generation_success"] = False
            record["json_valid"] = False
            record["clinical_evaluation_complete"] = None
            print(f"  RAG generation failed: {error}")

        save_result(record)

        if record["success"]:
            completed.add((vignette_id, "rag"))

    # ------------------------------------------
    # SUMMARY
    # ------------------------------------------

    total_expected = len(vignettes) * 2

    print("\n" + "=" * 62)
    print("EXPERIMENT RUN FINISHED")
    print(f"Successfully completed: {len(completed)}/{total_expected}")
    if at_risk:
        print(
            f"WARNING: {at_risk} prompts were over the context budget and may "
            "have been truncated. Check prompt_truncation_risk in the results."
        )
    print(f"Results saved to: {config.RESULT_FILE}")
    print("=" * 62)


if __name__ == "__main__":
    main()
