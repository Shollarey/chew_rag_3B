"""Single source of truth for the CHEW RAG pipeline.

In the old code, TOP_K was defined as 8 in config.py and hardcoded as 4 in
retrieval.py, and EMBED_MODEL was duplicated in indexing.py and retrieval.py.
config.py was never imported, so it was dead config. Everything now lives
here and nowhere else, which is what makes the run reproducible.
"""

from pathlib import Path

# --------------------------------------------------
# PATHS
# --------------------------------------------------

DATA_DIR = Path("data")
STORAGE_DIR = Path("storage")
RESULTS_DIRECTORY = Path("results")

# Source of truth for the corpus: the typed Section Two graph.
KNOWLEDGE_BASE_FILE = DATA_DIR / "section2_standing_order.json"

# Derived: one retrieval unit per line, built by build_retrieval_units.py.
# See dataloader.py for the expected schema.
UNITS_FILE = DATA_DIR / "retrieval_units.jsonl"

# Derived: the vector index, built by indexing.py.
INDEX_FILE = STORAGE_DIR / "vectors.npz"

VIGNETTES_FILE = DATA_DIR / "vignettes.xlsx"
GOLD_FILE = DATA_DIR / "retrieval_gold.jsonl"

# Bumped to v2 for the 3b-instruct run.
#
# experiment.py skips a (vignette, arm) pair whose record is already in this
# file, so reusing v1 here would have matched all 8 existing records, skipped
# every one of them, and produced an empty experiment that looked like a
# successful run. A new model needs a new file; the 1.5b results stay on disk
# as the comparison point.
RESULT_FILE = RESULTS_DIRECTORY / "exp_v2_results.jsonl"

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
TOP_K = 4

# Ceiling on chapter-overview units inside those TOP_K slots.
#
# A chapter overview names every condition and symptom in its chapter in a
# couple of hundred words, so it sits close to almost any query and outranks
# the specific decision row that actually answers it. Measured on the first
# vignette: overviews are 15% of the corpus but took 4 of the top 5 slots,
# leaving the model one decision row and three prefaces. One overview is useful
# orientation; more than one is the retriever answering a different question.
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
# Set RERANK_ENABLED = False to measure its contribution in the ablation.
RERANK_ENABLED = True
RERANK_MODEL = "BAAI/bge-reranker-base"
RERANK_MODE = "full"
RERANK_BATCH_SIZE = 32

# --------------------------------------------------
# GENERATION
# --------------------------------------------------

# Select the model to run:
# "qwen3_8b" or "qwen2_5_14b"

# ACTIVE_MODEL = "qwen2_5_14b"
ACTIVE_MODEL = "qwen3_8b"
# --------------------------------------------------
# MODEL PRESETS
# --------------------------------------------------

if ACTIVE_MODEL == "qwen3_8b":

    LLM_MODEL = "qwen3:8b"
    LLM_TEMPERATURE = 0.0
    LLM_CONTEXT_WINDOW = 4096
    LLM_MAX_OUTPUT_TOKENS = 1400
    LLM_THINKING = False

    # Preserve existing Qwen3 results.
    RESULTS_DIRECTORY_MODEL = RESULTS_DIRECTORY / "qwen3_8b"
    RESULTS_DIRECTORY_MODEL.mkdir(parents=True, exist_ok=True)
    RESULT_FILE = RESULTS_DIRECTORY_MODEL / "exp_v2_results.jsonl"


elif ACTIVE_MODEL == "qwen2_5_14b":

    LLM_MODEL = "qwen2.5:14b"
    LLM_TEMPERATURE = 0.0
    LLM_CONTEXT_WINDOW = 4096
    LLM_MAX_OUTPUT_TOKENS = 1400
    LLM_THINKING = None

    # Separate Qwen2.5 results.
    RESULTS_DIRECTORY_MODEL = RESULTS_DIRECTORY / "qwen2_5_14b"
    RESULTS_DIRECTORY_MODEL.mkdir(parents=True, exist_ok=True)
    RESULT_FILE = RESULTS_DIRECTORY_MODEL / "run_01.jsonl"


else:
    raise ValueError(f"Unknown ACTIVE_MODEL: {ACTIVE_MODEL}")


LLM_REQUEST_TIMEOUT = 600.0

# Warn if the assembled prompt is estimated to fill more than this fraction.
CONTEXT_SAFETY_MARGIN = 0.85

# --------------------------------------------------
# STAGED RETRIEVAL AND CONTEXT ASSEMBLY
# --------------------------------------------------
TOKENIZER = "auto"

MAX_CONFLICT_SIBLINGS = 1
DEMOTE_CHAPTER_CONTEXT = True
BUDGET_AWARE_ASSEMBLY = True
ASSEMBLY_SAFETY_TOKENS = 128

RERANK_MODE = "off"        # "off" | "window" | "full"
RERANK_WINDOW = 8

PARENT_CONTEXT_MODE = "attach"
PARENT_CONTEXT_MAX_CHAPTERS = 1
PARENT_CONTEXT_MAX_TOKENS = 350

MULTI_QUERY_ENABLED = True
MULTI_QUERY_MAX_QUERIES = 3

MMR_ENABLED = False
MMR_LAMBDA = 0.7

REQUIRE_ELIGIBILITY = True
NORMALISE_EVIDENCE_IDS = True

LLM_MAX_OUTPUT_TOKENS = 768
