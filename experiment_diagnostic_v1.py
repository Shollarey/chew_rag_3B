import json
import uuid
from datetime import datetime
from pathlib import Path

import pandas as pd
from llama_index.llms.ollama import Ollama

from prompts import SYSTEM_PROMPT, build_prompt
from retrieval import load_index, TOP_K


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

INPUT_FILE = Path("data/vignettes.xlsx")
RESULTS_DIRECTORY = Path("results")

# A new file keeps this diagnostic run separate from earlier pilots.
OUTPUT_FILE = RESULTS_DIRECTORY / "diagnostic_v1_results.jsonl"

MODEL_NAME = "qwen2.5:1.5b"
CONTEXT_WINDOW = 2048
TEMPERATURE = 0.0
MAX_OUTPUT_TOKENS = 384

RETRIEVAL_TOP_K = TOP_K


# --------------------------------------------------
# HELPER FUNCTIONS
# --------------------------------------------------

def load_vignettes():
    """Load and validate clinical vignettes from Excel."""

    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Vignette file not found: {INPUT_FILE}\n"
            "Place your Excel file at data/vignettes.xlsx."
        )

    df = pd.read_excel(INPUT_FILE)

    required_columns = {"vignette_id", "vignette"}
    missing_columns = required_columns - set(df.columns)

    if missing_columns:
        raise ValueError(
            f"Excel file is missing columns: {missing_columns}"
        )

    if df["vignette_id"].isna().any():
        raise ValueError("Some vignettes have missing IDs.")

    if df["vignette"].isna().any():
        raise ValueError("Some vignettes have missing clinical text.")

    df["vignette_id"] = df["vignette_id"].astype(str).str.strip()
    df["vignette"] = df["vignette"].astype(str).str.strip()

    if df["vignette_id"].duplicated().any():
        raise ValueError("Duplicate vignette IDs were found.")

    if (df["vignette"] == "").any():
        raise ValueError("Some vignettes contain empty text.")

    return df


def build_reference_context(retrieved_results):
    """Combine retrieved passages with their section metadata."""

    passages = []

    for rank, result in enumerate(retrieved_results, start=1):
        metadata = result.node.metadata or {}

        section_title = metadata.get("section_title", "Not specified")
        breadcrumb = metadata.get("breadcrumb", "Not specified")

        passages.append(
            f"[Passage {rank}]\n"
            f"Section: {section_title}\n"
            f"Location: {breadcrumb}\n"
            f"Content:\n{result.node.text}"
        )

    return "\n\n".join(passages)


def extract_retrieval_metadata(retrieved_results):
    """Extract retrieval scores, source information and text."""

    passages = []

    for rank, result in enumerate(retrieved_results, start=1):
        node = result.node
        metadata = node.metadata or {}

        passages.append({
            "rank": rank,
            "unit_id": node.id_,
            "similarity_score": result.score,
            "section_title": metadata.get("section_title"),
            "breadcrumb": metadata.get("breadcrumb"),
            "source_chunk_ids": metadata.get("source_chunk_ids"),
            "text": node.text
        })

    return passages


def extract_generation_metrics(completion):
    """Extract Ollama generation metadata when available."""

    raw = getattr(completion, "raw", None)

    # Some response wrappers expose a Pydantic object rather than a dict.
    if hasattr(raw, "model_dump"):
        raw = raw.model_dump()

    if not isinstance(raw, dict):
        raw = {}

    metric_names = (
        "prompt_eval_count",
        "eval_count",
        "prompt_eval_duration",
        "eval_duration",
        "total_duration",
        "load_duration",
        "done_reason"
    )

    return {
        name: raw.get(name)
        for name in metric_names
    }


def generate_response(llm, full_prompt):
    """Generate a response and capture execution and token metrics."""

    start_time = datetime.now()

    completion = llm.complete(full_prompt)

    elapsed_time = (
        datetime.now() - start_time
    ).total_seconds()

    generation_metrics = extract_generation_metrics(completion)

    return completion.text, elapsed_time, generation_metrics


def save_result(record):
    """Append each result immediately to the JSONL file."""

    with open(OUTPUT_FILE, "a", encoding="utf-8") as file:
        file.write(
            json.dumps(record, ensure_ascii=False, default=str) + "\n"
        )


def load_completed_pairs():
    """Identify vignette-arm combinations already completed successfully."""

    completed = set()

    if not OUTPUT_FILE.exists():
        return completed

    with open(OUTPUT_FILE, "r", encoding="utf-8") as file:
        for line in file:
            if not line.strip():
                continue

            try:
                record = json.loads(line)

                if record.get("success") is True:
                    completed.add((
                        str(record["vignette_id"]),
                        record["arm"]
                    ))

            except (json.JSONDecodeError, KeyError):
                continue

    return completed


def print_generation_metrics(metrics):
    """Print the most useful generation diagnostics."""

    prompt_tokens = metrics.get("prompt_eval_count")
    output_tokens = metrics.get("eval_count")
    stop_reason = metrics.get("done_reason")

    print(
        "Generation metrics: "
        f"prompt tokens={prompt_tokens}, "
        f"output tokens={output_tokens}, "
        f"stop reason={stop_reason}"
    )


# --------------------------------------------------
# MAIN EXPERIMENT
# --------------------------------------------------

def main():

    RESULTS_DIRECTORY.mkdir(parents=True, exist_ok=True)

    run_id = str(uuid.uuid4())

    print("\nCHEW STANDING ORDERS - LLM EXPERIMENT")
    print("=" * 55)

    # Load and validate vignettes
    vignettes = load_vignettes()

    print(f"Vignettes loaded: {len(vignettes)}")

    # Identify previously completed responses in this output file
    completed = load_completed_pairs()

    print(f"Previously completed responses: {len(completed)}")

    # Load local LLM
    print("\nLoading local language model...")

    llm = Ollama(
        model=MODEL_NAME,
        request_timeout=600.0,
        context_window=CONTEXT_WINDOW,
        temperature=TEMPERATURE,
        additional_kwargs={
            "num_predict": MAX_OUTPUT_TOKENS
        }
    )

    # Load retrieval index once
    print("Loading retrieval index...")

    index = load_index()

    retriever = index.as_retriever(
        similarity_top_k=RETRIEVAL_TOP_K
    )

    model_settings = {
        "model": MODEL_NAME,
        "context_window": CONTEXT_WINDOW,
        "temperature": TEMPERATURE,
        "max_output_tokens": MAX_OUTPUT_TOKENS,
        "retrieval_top_k": RETRIEVAL_TOP_K
    }

    print("\nStarting experiment...")
    print(f"Model: {MODEL_NAME}")
    print(f"Context window: {CONTEXT_WINDOW}")
    print(f"Maximum output tokens: {MAX_OUTPUT_TOKENS}")
    print(f"Top K: {RETRIEVAL_TOP_K}")
    print(f"Output: {OUTPUT_FILE}")
    print("=" * 55)

    # Process each vignette
    for position, row in enumerate(
        vignettes.itertuples(index=False),
        start=1
    ):

        vignette_id = str(row.vignette_id)
        vignette_text = str(row.vignette)

        clinical_domain = getattr(row, "clinical_domain", None)

        print(
            f"\n[{position}/{len(vignettes)}] "
            f"Processing {vignette_id}"
        )

        # ------------------------------------------
        # ARM A: BASELINE
        # ------------------------------------------

        if (vignette_id, "baseline") not in completed:

            print("Generating baseline response...")

            baseline_user_prompt = build_prompt(
                vignette=vignette_text,
                context=""
            )

            baseline_full_prompt = (
                f"{SYSTEM_PROMPT.strip()}\n\n"
                f"{baseline_user_prompt.strip()}"
            )

            baseline_record = {
                "run_id": run_id,
                "timestamp": datetime.now().astimezone().isoformat(),
                "vignette_id": vignette_id,
                "clinical_domain": clinical_domain,
                "vignette": vignette_text,
                "arm": "baseline",
                "model_settings": model_settings,
                "system_prompt": SYSTEM_PROMPT.strip(),
                "user_prompt": baseline_user_prompt,
                "full_prompt": baseline_full_prompt,
                "prompt_character_count": len(baseline_full_prompt),
                "retrieved_passages": [],
                "response": None,
                "execution_time_seconds": None,
                "generation_metrics": None,
                "success": False,
                "error": None
            }

            try:
                response, elapsed_time, generation_metrics = generate_response(
                    llm,
                    baseline_full_prompt
                )

                baseline_record["response"] = response
                baseline_record["execution_time_seconds"] = elapsed_time
                baseline_record["generation_metrics"] = generation_metrics
                baseline_record["success"] = True

                print(
                    f"Baseline completed in {elapsed_time:.1f} seconds."
                )
                print_generation_metrics(generation_metrics)

            except Exception as error:
                baseline_record["error"] = str(error)
                print(f"Baseline failed: {error}")

            save_result(baseline_record)

            if baseline_record["success"]:
                completed.add((vignette_id, "baseline"))

        else:
            print("Baseline already completed. Skipping.")

        # ------------------------------------------
        # CHECK WHETHER RAG IS ALREADY COMPLETED
        # ------------------------------------------

        if (vignette_id, "rag") in completed:
            print("RAG already completed. Skipping.")
            continue

        # ------------------------------------------
        # RETRIEVAL
        # ------------------------------------------

        print("Retrieving relevant passages...")

        try:
            retrieved_results = retriever.retrieve(vignette_text)

            retrieved_passages = extract_retrieval_metadata(
                retrieved_results
            )

            reference_context = build_reference_context(
                retrieved_results
            )

            print(f"Retrieved {len(retrieved_passages)} passages.")

        except Exception as error:

            rag_record = {
                "run_id": run_id,
                "timestamp": datetime.now().astimezone().isoformat(),
                "vignette_id": vignette_id,
                "clinical_domain": clinical_domain,
                "vignette": vignette_text,
                "arm": "rag",
                "model_settings": model_settings,
                "retrieved_passages": [],
                "response": None,
                "execution_time_seconds": None,
                "generation_metrics": None,
                "success": False,
                "error": f"Retrieval failed: {error}"
            }

            save_result(rag_record)

            print(f"Retrieval failed: {error}")
            continue

        # ------------------------------------------
        # ARM B: RAG
        # ------------------------------------------

        print("Generating RAG response...")

        rag_user_prompt = build_prompt(
            vignette=vignette_text,
            context=reference_context
        )

        rag_full_prompt = (
            f"{SYSTEM_PROMPT.strip()}\n\n"
            f"{rag_user_prompt.strip()}"
        )

        rag_record = {
            "run_id": run_id,
            "timestamp": datetime.now().astimezone().isoformat(),
            "vignette_id": vignette_id,
            "clinical_domain": clinical_domain,
            "vignette": vignette_text,
            "arm": "rag",
            "model_settings": model_settings,
            "system_prompt": SYSTEM_PROMPT.strip(),
            "user_prompt": rag_user_prompt,
            "full_prompt": rag_full_prompt,
            "prompt_character_count": len(rag_full_prompt),
            "retrieved_passages": retrieved_passages,
            "response": None,
            "execution_time_seconds": None,
            "generation_metrics": None,
            "success": False,
            "error": None
        }

        try:
            response, elapsed_time, generation_metrics = generate_response(
                llm,
                rag_full_prompt
            )

            rag_record["response"] = response
            rag_record["execution_time_seconds"] = elapsed_time
            rag_record["generation_metrics"] = generation_metrics
            rag_record["success"] = True

            print(
                f"RAG completed in {elapsed_time:.1f} seconds."
            )
            print_generation_metrics(generation_metrics)

        except Exception as error:
            rag_record["error"] = str(error)
            print(f"RAG generation failed: {error}")

        save_result(rag_record)

        if rag_record["success"]:
            completed.add((vignette_id, "rag"))

        print(f"Results saved for {vignette_id}.")

    # ------------------------------------------
    # COMPLETION SUMMARY
    # ------------------------------------------

    total_expected = len(vignettes) * 2
    total_completed = len(completed)

    print("\n" + "=" * 55)
    print("EXPERIMENT RUN FINISHED")
    print(f"Successfully completed: {total_completed}/{total_expected}")
    print(f"Results saved to: {OUTPUT_FILE}")
    print("=" * 55)


if __name__ == "__main__":
    main()
