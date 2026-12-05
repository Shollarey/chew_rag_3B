"""Single source of truth for the CHEW RAG pipeline.

In the old code, TOP_K was defined as 8 in config.py and hardcoded as 4 in
retrieval.py, and EMBED_MODEL was duplicated in indexing.py and retrieval.py.
config.py was never imported, so it was dead config. Everything now lives
here and nowhere else, which is what makes the run reproducible.

Rule for this file: every knob is defined exactly once. If a value needs a
different value per model, it belongs inside the preset, not after it. A value
assigned after the preset block silently wins over the preset and makes the
preset a lie -- that is how RERANK_MODE came to be set twice, and why
LLM_MAX_OUTPUT_TOKENS was 768 while both presets said 1400.
"""

import os
from pathlib import Path

# --------------------------------------------------
# PATHS
# --------------------------------------------------

DATA_DIR = Path("data")
STORAGE_DIR = Path("storage")
RESULTS_DIRECTORY = Path("results")
RUN_NAME = "v2-m3"
# RUN_NAME = "base_export"
# RUN_NAME = "gte_modernbert"

# Source of truth for the corpus: the typed Section Two graph.
KNOWLEDGE_BASE_FILE = DATA_DIR / "section2_standing_order.json"

# Derived: one retrieval unit per line, built by build_retrieval_units.py.
# See dataloader.py for the expected schema.
UNITS_FILE = DATA_DIR / "retrieval_units.jsonl"

# Derived: the vector index, built by indexing.py.
INDEX_FILE = STORAGE_DIR / "vectors.npz"

VIGNETTES_FILE = DATA_DIR / "vignettes.xlsx"
GOLD_FILE = DATA_DIR / "retrieval_gold.jsonl"

# Default result file, replaced by the model preset below.


RESULT_FILE = RESULTS_DIRECTORY / f"{RUN_NAME}.jsonl"

# --------------------------------------------------
# EMBEDDING
# --------------------------------------------------

EMBED_MODEL = "BAAI/bge-small-en-v1.5"
EMBED_BATCH_SIZE = 32

# bge-*-en-v1.5 is trained with this exact instruction on the QUERY ONLY.
# Applying it to documents as well destroys the asymmetry the model learned.
# Leaving it off entirely costs several points of recall. This is the single
# cheapest fix in the pipeline.
QUERY_INSTRUCTION = "Represent this sentence for searching relevant passages: "

# --------------------------------------------------
# RETRIEVAL
# --------------------------------------------------

# Final number of evidence blocks handed to the LLM.
#
# Was 4. The chapter overview is appended on top of this rather than counted
# inside it, so 6 here means six decision rows plus one overview.
TOP_K = 6

# Ceiling on chapter-overview units inside those TOP_K slots. Largely inert
# while PARENT_CONTEXT_MODE is "attach", because in that mode overviews are
# stripped out of the candidate race entirely and re-attached to the winners.
MAX_CONTEXT_UNITS = 1

# How many candidates each retriever contributes before fusion/reranking.
# Wider is better here: fusion and reranking only reorder, they cannot
# resurface something that was never retrieved.
CANDIDATE_K = 20

# Reciprocal rank fusion constant. 60 is the value from the original RRF
# paper and is the standard default.
RRF_K = 60

# Similarity is cosine, which here means embeddings normalised at build time
# plus a dot product. There is no metric to configure: that was a Chroma
# setting (hnsw:space) and the numpy index has no equivalent to get wrong.

# When a retrieved row belongs to a conflict group whose regulator item is
# still OPEN, also bring in the other members, explicitly labelled as
# disagreeing alternatives. This is the point of the conflict-group data:
# R-3 and R-10 are open, and the system must surface the disagreement rather
# than let the generator pick one silently.
#
# There is deliberately no adjacent-unit merging option. Units are decision
# rows, and retrieval_guidance says "do not chunk across rows": sibling rows
# share findings but diverge in action (sibling_set), so merging them would
# present two competing regimens as one passage.
EXPAND_OPEN_CONFLICTS = True

# Cross-encoder reranker. ~90 MB, roughly 22M params, CPU-friendly.
#
# RERANK_ENABLED is the only switch. RERANK_MODE is derived from it, because
# it was previously written here as "full" and then again further down as
# "off", and the later one silently won -- so the reranker was loaded on every
# run and never consulted.
#
# "window" is deliberate, not a compromise by accident. See ranking.py: on the
# 4-vignette candidate-pool dump, mode "full" let the cross-encoder push both
# correct malnutrition rows past rank 10 and put an ear-nose-throat row on a
# child with kwashiorkor. "window" reranks only the head of the fused list, so
# it can fix order among the rows that are already plausible without being
# able to promote something from depth eight.
RERANK_ENABLED = True
# RERANK_MODEL = "BAAI/bge-reranker-base"
RERANK_MODEL =  "BAAI/bge-reranker-v2-m3"
# RERANK_MODEL = "Alibaba-NLP/gte-reranker-modernbert-base"

RERANK_MODE = "window" if RERANK_ENABLED else "off"   # "off" | "window" | "full"
RERANK_BATCH_SIZE = 32

# --------------------------------------------------
# GENERATION
# --------------------------------------------------

# Select the model to run:
# "qwen3_8b", "qwen3_14b", "qwen2_5_14b" or "groq"

ACTIVE_MODEL = "qwen3_14b"
# ACTIVE_MODEL = "qwen2_5_14b"
# ACTIVE_MODEL = "qwen3_8b"
# ACTIVE_MODEL = "groq"  # Groq API: set GROQ_API_KEY and optionally GROQ_MODEL

# --------------------------------------------------
# MODEL PRESETS
# --------------------------------------------------
# Every per-model value lives in its branch. Nothing below this block may
# reassign any of these names.

if ACTIVE_MODEL == "qwen3_8b":

    LLM_MODEL = "qwen3:8b"
    LLM_PROVIDER = "ollama"
    LLM_TEMPERATURE = 0.0

    # 8192, not 4096. Qwen3-8B has a 32k native window, so 8192 needs no rope
    # scaling and costs no quality. At 4096 the reply reservation was 19% of
    # the window and the system prompt plus vignette took another 15%, which
    # left ~2450 tokens for evidence and pushed assembly to drop passages.
    LLM_CONTEXT_WINDOW = 8192

    # 1600, not 768. The flat contract makes the model quote admission
    # criteria verbatim in eligibility.criteria_met/unmet and list full
    # printed instructions as actions, so a six-row answer on the diarrhoea
    # and malnutrition vignettes genuinely runs past 768 and was being cut
    # mid-object. The 8192 window has room: 1600 leaves ~5500 tokens for
    # evidence, where ~2000 is used.
    LLM_MAX_OUTPUT_TOKENS = 1600

    # Qwen3's thinking block must be off. With it on, the model spent all
    # 768 output tokens thinking and returned an empty string with
    # done_reason "length".
    LLM_THINKING = False

    # Preserve existing Qwen3 results.
    RESULTS_DIRECTORY_MODEL = RESULTS_DIRECTORY / "qwen3_8b"
    RESULTS_DIRECTORY_MODEL.mkdir(parents=True, exist_ok=True)
    RESULT_FILE = RESULTS_DIRECTORY_MODEL / f"{RUN_NAME}.jsonl"


elif ACTIVE_MODEL == "qwen3_14b":

    LLM_MODEL = "qwen3:14b"
    LLM_PROVIDER = "ollama"
    LLM_TEMPERATURE = 0.0

    # Same 32k native window as the 8B, so 8192 needs no rope scaling.
    LLM_CONTEXT_WINDOW = 8192

    # Same reserve as the 8B. The 14B does not answer more briefly; it is the
    # same flat contract quoting the same rows, so cutting this back would
    # truncate the longest diarrhoea/malnutrition answers mid-object.
    LLM_MAX_OUTPUT_TOKENS = 1600

    # Qwen3 thinking must be off for the same reason it was off on the 8B:
    # untouched, the model spends the entire num_predict budget thinking and
    # returns an empty string with done_reason "length", which no schema
    # constraining can rescue.
    LLM_THINKING = False

    # Separate Qwen3-14B results -- never overwrite the 8B or 2.5-14B runs.
    RESULTS_DIRECTORY_MODEL = RESULTS_DIRECTORY / "qwen3_14b"
    RESULTS_DIRECTORY_MODEL.mkdir(parents=True, exist_ok=True)
    RESULT_FILE = RESULTS_DIRECTORY_MODEL / f"{RUN_NAME}.jsonl"


elif ACTIVE_MODEL == "qwen2_5_14b":

    LLM_MODEL = "qwen2.5:14b"
    LLM_PROVIDER = "ollama"
    LLM_TEMPERATURE = 0.0
    LLM_CONTEXT_WINDOW = 8192
    LLM_MAX_OUTPUT_TOKENS = 1600
    LLM_THINKING = None

    # Separate Qwen2.5 results.
    RESULTS_DIRECTORY_MODEL = RESULTS_DIRECTORY / "qwen2_5_14b"
    RESULTS_DIRECTORY_MODEL.mkdir(parents=True, exist_ok=True)
    RESULT_FILE = RESULTS_DIRECTORY_MODEL / "run_01.jsonl"


elif ACTIVE_MODEL == "groq":

    # Groq is an inference provider, not a model. Set GROQ_API_KEY in the
    # environment; GROQ_MODEL names the exact model served by Groq, so the
    # manuscript can report it precisely and the preset can change without
    # editing config.py if Groq adds or renames a variant.
    LLM_PROVIDER = "groq"
    LLM_MODEL = os.environ.get("GROQ_MODEL", "openai/gpt-oss-120b")
    GROQ_API_BASE = os.environ.get("GROQ_API_BASE", "https://api.groq.com/openai/v1")

    # Same task contract as the local arms; only the transport changes.
    LLM_TEMPERATURE = 0.0
    LLM_CONTEXT_WINDOW = 8192
    LLM_MAX_OUTPUT_TOKENS = 1600
    LLM_THINKING = None

    # Separate results -- never mix hosted-model runs with local ones.
    RESULTS_DIRECTORY_MODEL = RESULTS_DIRECTORY / "groq"
    RESULTS_DIRECTORY_MODEL.mkdir(parents=True, exist_ok=True)
    RESULT_FILE = RESULTS_DIRECTORY_MODEL / f"{RUN_NAME}.jsonl"


else:
    raise ValueError(f"Unknown ACTIVE_MODEL: {ACTIVE_MODEL}")


LLM_REQUEST_TIMEOUT = 600.0

# Warn if the assembled prompt is estimated to fill more than this fraction.
# Printed diagnostic only; the real budget is computed explicitly from the
# window minus the reserved reply in experiment.py.
CONTEXT_SAFETY_MARGIN = 0.85

# --------------------------------------------------
# STAGED RETRIEVAL AND CONTEXT ASSEMBLY
# --------------------------------------------------

TOKENIZER = "auto"

MAX_CONFLICT_SIBLINGS = 1
DEMOTE_CHAPTER_CONTEXT = True
BUDGET_AWARE_ASSEMBLY = True
ASSEMBLY_SAFETY_TOKENS = 128

# How deep the reranker's authority runs in "window" mode: only the first
# RERANK_WINDOW fused candidates are reordered, everything behind keeps its
# fusion position.
RERANK_WINDOW = 8

# "attach" means: strip chapter overviews out of the candidate race, then
# append one to whatever rows won. Any other value leaves overviews competing
# for slots, which the code's own comment calls the easiest thing in the
# corpus to score highly -- and a competing overview arrives with
# is_parent_context False, so it renders as an ordinary passage and loses the
# "do not copy anything from it into red_flags" warning. The overview is
# appended on top of top_k, so it costs no slot.
PARENT_CONTEXT_MODE = "attach"       # "attach" | "compete" | "off"
PARENT_CONTEXT_MAX_CHAPTERS = 1
PARENT_CONTEXT_MAX_TOKENS = 350

MULTI_QUERY_ENABLED = True
MULTI_QUERY_MAX_QUERIES = 3

MMR_ENABLED = False
MMR_LAMBDA = 0.7

REQUIRE_ELIGIBILITY = True
NORMALISE_EVIDENCE_IDS = True