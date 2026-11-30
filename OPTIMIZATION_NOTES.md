# Optimising the CHEW retrieval pipeline

Target: CPU-only, 8 GB RAM, same file layout.

---

## What was actually wrong

Six defects, ordered by how much they cost.

**1. The index used the wrong distance metric.** `client.create_collection(name=...)`
defaults to `hnsw:space = "l2"`. bge-small is trained for cosine. The parameter
is fixed at creation and cannot be changed afterwards, so every index the old
script built ranked with a metric the model was never trained on. Nothing in the
output reveals this — only the ordering.

**2. The BGE query instruction was missing.** `BAAI/bge-*-en-v1.5` expects queries
prefixed with `Represent this sentence for searching relevant passages: `, and
that prefix must go on the *query only*, never on documents. Omitting it costs
several points of recall for free.

**3. Silent prompt truncation invalidated the RAG arm.** `experiment.py` set
`context_window=2048`. Llama-index passes that as Ollama's `num_ctx`, and Ollama
truncates from the **front** of the prompt when it overflows. With 4–5 passages
of ~450 tokens plus system prompt and instructions, the prompt exceeded 2048
routinely, so the part deleted was the system prompt — the anti-hallucination
guardrail — while all the passages survived. The baseline arm, with no context,
never hit this. So the two arms were not only receiving different information,
one of them was periodically losing its instructions. Any comparison between
them was unsound. Now: `num_ctx = 4096`, every prompt is sized, and
`prompt_truncation_risk` is written into each record.

**4. Two of three config values were not the ones in use.** `config.py` declared
`TOP_K = 8` and was never imported. `retrieval.py` hardcoded `TOP_K = 4`.
`EMBED_MODEL` was duplicated in two files. Consolidated into `config.py`.

**5. `retrieve()` reloaded the embedding model on every call.** `retrieve()`
called `load_index()`, which constructed `HuggingFaceEmbedding` each time. Invisible
in `main()` because it ran once; fatal in a loop. Now a process-level singleton.

**6. Chunking destroyed the unit it was supposed to produce.** The old pipeline
grouped table rows into documents, then re-split every document at 450 tokens.
Section Two's own `retrieval_guidance` says: *"Chunk per decision row. Each row is
self-contained: findings, judgement, actions, page. Do not chunk across rows or
chapters."* A 450-token split cuts a row's findings away from the actions they
route to, and the row stops being interpretable. `build_retrieval_units.py`
replaces both deleted build scripts and does not split at all.

---

## Retrieval design

Hybrid, because a dense-only retriever is unreliable on this vocabulary. The
corpus is dense in drug names, printed dose strings (`62.5mg`, `AMXDOSAGE`),
abbreviations (`mRDT`, `LLIN`, `DT`) and page numbers. `"mRDT negative"` and
`"mRDT positive"` embed close together because the sentences are otherwise
identical, so vector search will return the inverted-logic row. BM25 keys on the
exact token and separates them.

Fusion is **reciprocal rank fusion**, not weighted score addition. BM25 scores
are unbounded and corpus-dependent; cosine sims live in [-1, 1]. Adding them
needs a normalisation constant you would then have to justify. RRF uses only
rank position, so no calibration is required.

A cross-encoder (`ms-marco-MiniLM-L-6`, ~90 MB) then reranks top-20 → top-5.
Roughly 0.5 s per query on CPU.

### Why numpy and not Chroma

Originally this used Chroma. It will not install on Windows: `chromadb` depends
on `chroma-hnswlib`, which ships no prebuilt wheel for recent Python and falls
back to compiling against Visual C++.

Installing 2 GB of build tools would have fixed the symptom. The better fix is
that HNSW is the wrong tool at this size. 232 units x 384 dimensions is a 356 KB
array; an exact matrix multiply over it takes microseconds and gives the same
ranking on every run, whereas HNSW is approximate and its recall depends on
`search_ef`. So `indexing.py` writes `storage/vectors.npz` — normalised
embeddings plus their unit_ids — and `retrieval.py` scores with `embeddings @ q`.
No native dependency, no approximation, no metric to misconfigure.

Text and metadata are not duplicated into the index; they stay in
`retrieval_units.jsonl` and are joined on `unit_id` at load time. If the index
and the unit file ever disagree, retrieval raises rather than silently scoring
the wrong text.

| Stage | Units in | Units out |
|---|---|---|
| BM25 | 195 rows + 37 contexts | 20 |
| Dense (bge-small, cosine) | 232 | 20 |
| RRF fusion | 40 | 20 |
| Cross-encoder | 20 | 5 |

Corpus is small enough that all of this is milliseconds plus the reranker.

### Two unit types

- `row` — one per decision row. Primary retrieval target.
- `chapter_context` — overview + printed HISTORY and EXAMINATION boxes.

Rows reference those boxes instead of restating them ("No abnormality found on
checking child health card"), so a row retrieved alone can be uninterpretable.
Both the JSON and the markdown recommend this split.

### Conflict surfacing

R-3 (ear-discharge severity) and R-10 (Vitamin A dose bands) are **open** in the
regulator register. When a retrieved row belongs to an open conflict group, the
other members are appended, explicitly labelled `[CONFLICTING PASSAGE]`, and the
generator is instructed to report both rather than choose. Without this the model
presents whichever row ranked first as the answer.

R-1 is **settled**: the numbered revision governs and the `draft` /
`draft_continued` chapter objects *"must not be used for clinical routing"*. Those
chapters are excluded at build time. Set `EXCLUDE_SUPERSEDED = False` in
`build_retrieval_units.py` to keep them for an ablation.

---

## Run order

```bash
pip install -r requirements.txt
python _verify_build.py                                    # no models needed
python build_retrieval_units.py                            # JSON -> units
python indexing.py                                         # units -> vectors.npz
python retrieval.py "child with cough and fast breathing"
```

Then, before running the experiment:

```bash
python retrieval_eval.py --dump      # writes results/retrieval_dump.csv
# mark relevant rows by hand -> data/retrieval_gold.jsonl
python retrieval_eval.py --modes vector bm25 hybrid
```

The last command gives you, per retriever, R@k, MRR and nDCG. That is the number
your thesis needs: it separates "retrieval never found the row" from "the model
ignored it". Without it, a small baseline-vs-RAG gap is uninterpretable.

Then:

```bash
python experiment.py                 # resumable, appends to results/
```

---

## 8 GB CPU settings

Ollama, set as Windows environment variables:

```
OLLAMA_NUM_PARALLEL=1        # one request at a time; avoids 2x KV cache
OLLAMA_MAX_LOADED_MODELS=2
OLLAMA_KEEP_ALIVE=30m        # stops reloading 1 GB of weights between calls
OLLAMA_NUM_THREADS=<physical cores, not logical>
```

Rough memory in use at query time:

| Component | ~RAM |
|---|---|
| qwen2.5:1.5b Q4 + 4096 ctx | 1.4 GB |
| bge-small-en-v1.5 | 0.15 GB |
| ms-marco-MiniLM-L-6 | 0.10 GB |
| Chroma + BM25 index | < 0.05 GB |

Comfortable. `OLLAMA_KEEP_ALIVE` matters more than any of these: reloading the
model per call is usually the dominant latency, not inference.

---

## What to report, and two judgement calls

The ablations are already wired up — `--modes vector bm25 hybrid`, `--no-rerank`,
`EXCLUDE_SUPERSEDED`. Run them so each component is measured on this corpus
rather than asserted.

Two things are yours to decide, not mine:

**The CG-1 / R-1 tension.** R-1 settled that superseded drafts must not be used
for clinical routing, but R-3 is open and treats all three 2.20 rows as live, and
CG-1 lists a `draft` row as a member. The draft chapter is excluded at build time
here, so CG-1 currently expands to only the `numbered_revision` row and the
conflict is never surfaced. If R-3's intent is that the conflict must be
displayed, the draft rows need to be kept as conflict-only units — never
retrievable on their own, but available for expansion. That is a small change to
`build_retrieval_units.py` and a question about what the source authorises.

**Model size.** qwen2.5:1.5b will follow the no-invention instructions
imperfectly regardless of retrieval quality, and that failure will look like a
retrieval failure in your results. qwen2.5:3b-instruct at Q4 is ~1.9 GB and still
fits here with everything else loaded. If the retrieval numbers are good but the
generation arm is weak, this is the first thing to change — and `retrieval_eval.py`
existing is what lets you tell those two cases apart.
