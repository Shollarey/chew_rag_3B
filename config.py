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
RERANK_MODEL = "cross-encoder/ms-marco-MiniLM-L-6-v2"
RERANK_BATCH_SIZE = 32

# How much authority the cross-encoder has over the fused candidate list.
#
# "off": fusion order is final, the weights are never loaded.
# "window": only the first RERANK_WINDOW fused candidates get reranked; the
#   rest keep their fusion position, so the reranker cannot promote something
#   from deep in the pool.
# "full": the audited behaviour, rerank the entire pool.
#
# Default is "off" because the 4-vignette pool dump found the cross-encoder
# demoting the correct chapter, not merely failing to promote it. SRC29 is the
# clearest: fusion put the two malnutrition rows at ranks 1 and 2, the
# reranker moved them to 7 and 11, and the run applied an ear-nose-throat row
# marked "mild condition" to a child with kwashiorkor. SRC32 promoted the same
# ENT row to rank 1 independently. See ANALYSIS_FINDINGS.md.
RERANK_MODE = "off"
RERANK_WINDOW = 8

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
    LLM_MAX_OUTPUT_TOKENS = 512
    LLM_THINKING = False

    # Preserve existing Qwen3 results.
    RESULTS_DIRECTORY_MODEL = RESULTS_DIRECTORY / "qwen3_8b"
    RESULTS_DIRECTORY_MODEL.mkdir(parents=True, exist_ok=True)
    RESULT_FILE = RESULTS_DIRECTORY_MODEL / "exp_v2_results.jsonl"


elif ACTIVE_MODEL == "qwen2_5_14b":

    LLM_MODEL = "qwen2.5:14b"
    LLM_TEMPERATURE = 0.0
    LLM_CONTEXT_WINDOW = 4096
    LLM_MAX_OUTPUT_TOKENS = 512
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
# CONTEXT BUDGET, SELECTION AND OUTPUT CONTRACT
# --------------------------------------------------
# Everything below was added after the arm-level audit of the 32-vignette
# run. Each setting answers a measured failure, not a hypothetical one; the
# diagnosis is in ANALYSIS_FINDINGS.md and the note beside each knob says
# which vignette demonstrated the problem.

# Conflict expansion is what pushed three vignettes over the context window.
# CG-3 adds two siblings at TOP_K=4, which is six passages and ~250 tokens of
# extra header per vignette, and those three records (SRC5, SRC7, SRC8) are
# exactly the ones that came back with broken schemas. One sibling still shows
# the generator that the source disagrees with itself; two is a quota of
# noise competing with the decision row that actually classifies the patient.
MAX_CONFLICT_SIBLINGS = 1

# Chapter overviews are 15% of the corpus (34 of 222 units), carry no decision
# row, cost a median 492 tokens in the rendered context and up to 960, and
# ranked position 1 in eight of the 32 vignettes. MAX_CONTEXT_UNITS caps how many get in; this decides
# where they sit when the window is short. True means a decision row always
# outranks an overview, so the overview only survives if slots are left over.
# Set False to reproduce the audited run.
DEMOTE_CHAPTER_CONTEXT = True

# Assembly drops the lowest-priority passage rather than assembling past the
# window and letting Ollama silently delete the front of the prompt -- which
# deletes the system prompt, i.e. the grounding rules. Dropped unit ids are
# recorded on each record so a truncated prompt is never invisible again.
BUDGET_AWARE_ASSEMBLY = True

# Slack kept free at the end of the window. The assembly budget is the prompt
# budget minus the system prompt minus the vignette minus this; the model's own
# answer then comes out of what remains.
ASSEMBLY_SAFETY_TOKENS = 128

# The dominant RAG-specific failure in the audit was precondition skipping:
# applying a row's action block without checking that the patient meets the
# row's stated criteria (SRC3, SRC25, SRC30 all failed this way, and SRC30 vs
# SRC31 proves the drug knowledge is fine and only the gating is missing).
# REQUIRE_ELIGIBILITY asks the model to copy the row's criteria and mark which
# the vignette does not support BEFORE it writes actions.
REQUIRE_ELIGIBILITY = True

# Evidence ids were wrong in ~32/32 records, in formats like "2.3::rowII::I"
# and "2.6::row I::I::Chapter 2.6 DIARRHOEA". That is a formatting bug scoring
# against the RAG arm, not a retrieval failure, so it is repaired on read
# instead of being counted as evidence the model never found.
NORMALISE_EVIDENCE_IDS = True

# The eligibility block costs roughly 60-90 output tokens on top of the
# existing six keys. 512 was already tight enough to truncate mid-object.
LLM_MAX_OUTPUT_TOKENS = 768

# --------------------------------------------------
# STAGED RETRIEVAL AND CONTEXT ASSEMBLY
# --------------------------------------------------
# The four settings below separate retrieval into the stages the audit kept
# collapsing into one: what is a candidate, what gets ranked, what is evidence,
# and what extra context that evidence needs.

# Token counting. "auto" uses tiktoken's cl100k_base when it is installed, and
# falls back to characters/3.5 otherwise. cl100k is not qwen2.5's tokenizer, so
# it is a closer proxy rather than an exact count; the name of the counter that
# produced a number is written onto every record.
TOKENIZER = "auto"

# How a decision row gets its parent section. "attach" keeps chapter overviews
# out of the candidate race entirely and attaches the parent of the rows that
# won, capped below. "compete" is the audited behaviour, where an overview
# outranks its own rows and eats a slot.
PARENT_CONTEXT_MODE = "attach"

# At most this many parent sections, and this many tokens each. A parent is
# orientation -- section heading and classification -- not a second evidence
# block, so it is truncated on a line boundary rather than left whole.
PARENT_CONTEXT_MAX_CHAPTERS = 1
PARENT_CONTEXT_MAX_TOKENS = 350

# Controlled multi-query retrieval. The vignette's own wording is kept as the
# first query and is the only text the model sees; the extra queries substitute
# guideline vocabulary for phrases already present. See query_expansion.py.
# This is the only lever that reaches SRC19's pneumonia row, which no ordering
# of the single-query pool can surface (it sits at rank 17 of 20).
MULTI_QUERY_ENABLED = True
MULTI_QUERY_MAX_QUERIES = 3

# Maximal marginal relevance over the selected evidence, so the window covers
# different decision elements instead of three rewordings of one. Off by
# default: it should be measured (experiment R4), not assumed.
MMR_ENABLED = False
MMR_LAMBDA = 0.7
