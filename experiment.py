"""Run the baseline and RAG arms over the clinical vignettes.

Changes from the previous version:

1. num_ctx is 4096, not 2048. Ollama silently drops tokens off the FRONT of
   the prompt when the window is exceeded, so the old setting could delete
   the system prompt -- the anti-hallucination guardrail -- while leaving the
   passages intact. Every prompt is now sized and the risk is recorded
   explicitly in the output, so a truncated run is visible rather than
   looking like a badly-behaved model.

2. Retrieval goes through the hybrid retriever, and every passage's
   provenance (chapter, row, printed page, severity, referral modality) is
   stored with the response, so a reviewer can check the source page.

3. The retrieval configuration is written into each record. Without it the
   results file cannot tell you which settings produced which answer, which
   makes any ablation impossible to reconstruct after the fact.
"""

import json
import urllib.request
import uuid
from datetime import datetime

import pandas as pd
from llama_index.llms.ollama import Ollama

import config
from context_assembly import assemble_context, estimate_tokens
from prompts import SYSTEM_PROMPT, build_prompt
from responses import check_evidence, parse_json_response
from retrieval import get_retriever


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


# Rough characters-per-token for English prose. Deliberately conservative:
# over-estimating triggers a warning you can dismiss, under-estimating lets a
# truncated run through unnoticed.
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
                if record.get("success") is True:
                    completed.add((str(record["vignette_id"]), record["arm"]))
            except (json.JSONDecodeError, KeyError):
                continue

    return completed


def generate_response(llm, full_prompt):
    start_time = datetime.now()
    response = llm.complete(full_prompt)
    elapsed = (datetime.now() - start_time).total_seconds()
    return str(response), elapsed


# --------------------------------------------------
# MAIN
# --------------------------------------------------

def main():
    require_ollama()

    config.RESULTS_DIRECTORY.mkdir(parents=True, exist_ok=True)

    run_id = str(uuid.uuid4())

    print("\nCHEW STANDING ORDERS - LLM EXPERIMENT")
    print("=" * 62)

    vignettes = load_vignettes()
    print(f"Vignettes loaded: {len(vignettes)}")

    completed = load_completed_pairs()
    print(f"Previously completed responses: {len(completed)}")

    print("\nLoading local language model...")

    llm_kwargs = {
        "model": config.LLM_MODEL,
        "request_timeout": config.LLM_REQUEST_TIMEOUT,
        "context_window": config.LLM_CONTEXT_WINDOW,
        "temperature": config.LLM_TEMPERATURE,
        "additional_kwargs": {
            "num_predict": config.LLM_MAX_OUTPUT_TOKENS
        },
    }

    # Apply Qwen3-specific thinking configuration only when required.
    if config.LLM_THINKING is not None:
        llm_kwargs["thinking"] = config.LLM_THINKING

    llm = Ollama(**llm_kwargs)

    print("Loading hybrid retriever (embedder, BM25, reranker)...")
    retriever = get_retriever()

    model_settings = {
        "model": config.LLM_MODEL,
        "context_window": config.LLM_CONTEXT_WINDOW,
        "temperature": config.LLM_TEMPERATURE,
        "max_output_tokens": config.LLM_MAX_OUTPUT_TOKENS,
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
    }

    budget_tokens = int(config.LLM_CONTEXT_WINDOW * config.CONTEXT_SAFETY_MARGIN)
    at_risk = 0

    print("\nStarting experiment...")
    print(f"Model:     {config.LLM_MODEL}")
    print(f"num_ctx:   {config.LLM_CONTEXT_WINDOW}")
    print(f"Prompt budget: ~{budget_tokens} tokens")
    print(f"Top K:     {config.TOP_K}")
    print(f"Output:    {config.RESULT_FILE}")
    print("=" * 62)

    for position, row in enumerate(vignettes.itertuples(index=False), start=1):
        vignette_id = str(row.vignette_id)
        vignette_text = str(row.vignette)
        clinical_domain = getattr(row, "clinical_domain", None)

        print(f"\n[{position}/{len(vignettes)}] {vignette_id}")

        def prompt_size(full_prompt):
            estimate = estimate_tokens(full_prompt)
            risk = estimate > budget_tokens
            if risk:
                print(
                    f"  WARNING: prompt is ~{estimate} tokens, above the "
                    f"~{budget_tokens} budget. Ollama will truncate the front."
                )
            return estimate, risk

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
                "success": False,
                "error": None,
            }

            try:
                response, elapsed = generate_response(llm, full_prompt)
                record["response"] = response
                record["execution_time_seconds"] = elapsed
                record["parsed"] = parse_json_response(response)
                if record["parsed"] is None:
                    record["parse_error"] = "response is not valid JSON"
                    print("  WARNING: baseline response is not valid JSON.")
                record["success"] = True
                print(f"  Baseline done in {elapsed:.1f}s.")
            except Exception as error:
                record["error"] = str(error)
                print(f"  Baseline failed: {error}")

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
            "retrieved_passages": passages,
            "response": None,
            "execution_time_seconds": None,
            "success": False,
            "error": None,
        }

        try:
            response, elapsed = generate_response(llm, full_prompt)
            record["response"] = response
            record["execution_time_seconds"] = elapsed
            record["parsed"] = parse_json_response(response)
            if record["parsed"] is None:
                record["parse_error"] = "response is not valid JSON"
                print("  WARNING: RAG response is not valid JSON.")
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
            record["success"] = True
            print(f"  RAG done in {elapsed:.1f}s.")
        except Exception as error:
            record["error"] = str(error)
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
