"""Hybrid retrieval: BM25 + dense vectors, fused, then reranked.

Why hybrid on this corpus specifically. There are 195 decision rows and the
vocabulary is dense with things a dense encoder is unreliable on: drug names
(amoxicillin, cotrimoxazole, promethazine), printed dose strings (62.5mg,
AMXDOSAGE), abbreviations (mRDT, LLIN, DT, APH), and page numbers. A
bge-small embedding of "mRDT negative" and one of "mRDT positive" land close
together because the sentences are otherwise identical, so a vector-only
retriever will happily return the inverted-logic row. BM25 keys on the exact
token and separates them.

Why RRF rather than weighted score addition. BM25 scores are unbounded and
corpus-dependent; cosine similarities live in [-1, 1]. Adding them requires
normalisation that is itself a tuning parameter you would then have to
defend. Reciprocal rank fusion uses only rank position, so it needs no
calibration between the two measures.

Why a reranker. Both retrievers score the query against the passage
independently, which cannot capture "this row's findings actually match this
patient". A cross-encoder reads them together. top-20 -> top-5 is a cheap
place to spend ~0.5 s per query.

Also fixed here: the old retrieve() called load_index() on every call, which
re-instantiated the embedding model each time. It was invisible because
main() only called it once, but in any loop it reloaded 130 MB of weights per
query.
"""

import argparse
import re
from collections import defaultdict
from dataclasses import dataclass

import numpy as np
from rank_bm25 import BM25Okapi
from sentence_transformers import CrossEncoder, SentenceTransformer

import config
from dataloader import load_units
from query_expansion import expand_queries
from ranking import apply_rerank
from tokens import truncate_to_tokens

_TOKEN_RE = re.compile(r"[a-z0-9]+(?:[./-][a-z0-9]+)*")


def _tokenize(text):
    """Lowercase word tokens that keep the shapes clinical text depends on.

    Keeps "62.5", "6/7" and "500mg" as single tokens instead of shredding
    them into "62", "5" and "500", "mg", which is what a plain .split() plus
    strip-punctuation would do and what would break dose matching.
    """
    return _TOKEN_RE.findall(str(text).lower())


@dataclass
class RetrievedUnit:
    unit_id: str
    text: str
    metadata: dict
    vector_rank: int = None
    bm25_rank: int = None
    fusion_score: float = 0.0
    rerank_score: float = None
    similarity: float = None
    order: int = 0
    is_conflict_expansion: bool = False
    is_parent_context: bool = False
    parent_of: list = None
    parent_truncated: bool = False

    @property
    def block_type(self):
        return self.metadata.get("block_type")

    @property
    def section_title(self):
        return self.metadata.get("section_title")

    @property
    def page(self):
        return self.metadata.get("page_start")

    def as_record(self):
        return {
            "unit_id": self.unit_id,
            "unit_type": self.block_type,
            "chapter_id": self.metadata.get("chapter_id"),
            "variant": self.metadata.get("variant"),
            "row_id": self.metadata.get("row_id"),
            "page": self.page,
            "section_title": self.section_title,
            "severity_raw": self.metadata.get("severity_raw"),
            "referral_modality": self.metadata.get("referral_modality"),
            "dose_unresolved": self.metadata.get("dose_unresolved"),
            "conflict_group": self.metadata.get("conflict_group"),
            "unresolved_register_item": self.metadata.get("unresolved_register_item"),
            "vector_rank": self.vector_rank,
            "bm25_rank": self.bm25_rank,
            "fusion_score": self.fusion_score,
            "rerank_score": self.rerank_score,
            "similarity": self.similarity,
            "is_conflict_expansion": self.is_conflict_expansion,
            "is_parent_context": self.is_parent_context,
            "parent_of": list(self.parent_of or []),
            "parent_truncated": self.parent_truncated,
            "text": self.text,
        }


class HybridRetriever:
    """Loads once, serves many queries. Keeps every model resident."""

    def __init__(self, use_reranker=None, force_reranker=False):
        self.use_reranker = (
            config.RERANK_ENABLED if use_reranker is None else use_reranker
        )

        if not config.INDEX_FILE.exists():
            raise FileNotFoundError(
                f"Vector index not found at {config.INDEX_FILE}. "
                "Run indexing.py first."
            )

        store = np.load(config.INDEX_FILE, allow_pickle=False)
        self.embeddings = store["embeddings"]
        self.ids = store["ids"].tolist()

        if not self.ids:
            raise ValueError("The index is empty. Re-run indexing.py.")

        # Text and metadata live only in the unit file, so the index cannot
        # disagree with the corpus about what a unit says. Join on unit_id.
        units = load_units(config.UNITS_FILE, verbose=False)
        units_by_id = {unit["unit_id"]: unit for unit in units}

        missing = [unit_id for unit_id in self.ids if unit_id not in units_by_id]
        if missing:
            raise ValueError(
                f"{len(missing)} indexed units are missing from "
                f"{config.UNITS_FILE}, e.g. {missing[:3]}. The index and the "
                "unit file have drifted apart; re-run indexing.py."
            )

        self.texts = [units_by_id[unit_id]["text"] for unit_id in self.ids]
        self.metas = [units_by_id[unit_id] for unit_id in self.ids]

        self.by_id = {
            unit_id: (units_by_id[unit_id]["text"], units_by_id[unit_id])
            for unit_id in self.ids
        }

        # Unit id -> row in self.embeddings, for MMR and for parent lookup.
        self.row_of = {unit_id: index for index, unit_id in enumerate(self.ids)}

        self._conflict_members = defaultdict(list)
        for unit_id, meta in zip(self.ids, self.metas):
            group = meta.get("conflict_group")
            if group:
                self._conflict_members[group].append(unit_id)

        self._bm25 = BM25Okapi([_tokenize(text) for text in self.texts])

        self.embed_model = SentenceTransformer(config.EMBED_MODEL)

        # With RERANK_MODE = "off" the cross-encoder has no authority over the
        # ordering, so loading ~90 MB of weights that never run is pure cost.
        # force_reranker exists for the A/B in compare_rerank.py, which has to
        # measure "off" and "full" in the same process.
        self.reranker = None
        if self.use_reranker and (
            force_reranker or config.RERANK_MODE != "off"
        ):
            self.reranker = CrossEncoder(
                config.RERANK_MODEL,
                max_length=512,
            )

    # --------------------------------------------------
    # INDIVIDUAL RETRIEVERS
    # --------------------------------------------------

    def vector_search(self, query, k):
        # The instruction prefix is applied to the query only. bge-*-en-v1.5
        # was trained with this asymmetry; omitting it costs recall.
        embedding = self.embed_model.encode(
            config.QUERY_INSTRUCTION + query,
            normalize_embeddings=True,
            convert_to_numpy=True,
        ).astype(np.float32)

        # Both sides are L2-normalised, so the dot product IS the cosine
        # similarity. Exact, not approximate, and deterministic.
        scores = self.embeddings @ embedding

        depth = min(k, len(self.ids))
        top = np.argpartition(-scores, depth - 1)[:depth]
        top = top[np.argsort(-scores[top])]

        return [(self.ids[index], float(scores[index])) for index in top]

    def bm25_search(self, query, k):
        scores = self._bm25.get_scores(_tokenize(query))
        ranked = sorted(
            range(len(scores)),
            key=lambda index: scores[index],
            reverse=True,
        )[:k]
        return [self.ids[index] for index in ranked if scores[index] > 0]

    # --------------------------------------------------
    # FUSION
    # --------------------------------------------------

    def fuse(self, vector_hits, bm25_hits, k):
        """Reciprocal rank fusion over the two ranked lists."""
        vector_rank = {unit_id: rank for rank, (unit_id, _) in enumerate(vector_hits, start=1)}
        bm25_rank = {unit_id: rank for rank, unit_id in enumerate(bm25_hits, start=1)}
        fused = self.fuse_many([vector_hits, bm25_hits], k)
        return [
            (unit_id, score, vector_rank.get(unit_id), bm25_rank.get(unit_id))
            for unit_id, score in fused
        ]

    def fuse_many(self, rank_lists, k):
        """RRF across any number of ranked lists.

        Multi-query retrieval produces one list per query formulation, and RRF
        is what makes that safe to add: a unit that several phrasings agree on
        rises, and the original query's ordering is not overwritten by a
        variant. Lists are (unit_id, score) or unit_id sequences.
        """
        scores = defaultdict(float)

        for hits in rank_lists:
            for rank, item in enumerate(hits, start=1):
                unit_id = item[0] if isinstance(item, tuple) else item
                scores[unit_id] += 1.0 / (config.RRF_K + rank)

        ordered = sorted(scores.items(), key=lambda pair: pair[1], reverse=True)[:k]
        return [(unit_id, score) for unit_id, score in ordered]

    # --------------------------------------------------
    # RERANKING
    # --------------------------------------------------

    def rerank(self, query, units):
        if not self.reranker or not units:
            return units

        pairs = [(query, unit.text) for unit in units]
        scores = self.reranker.predict(
            pairs,
            batch_size=config.RERANK_BATCH_SIZE,
            show_progress_bar=False,
        )

        for unit, score in zip(units, scores):
            unit.rerank_score = float(score)

        return sorted(units, key=lambda unit: unit.rerank_score, reverse=True)

    # --------------------------------------------------
    # CONFLICT SURFACING
    # --------------------------------------------------

    def _expand_open_conflicts(self, units):
        """Append the sibling rows of an OPEN conflict group.

        R-3 (ear discharge severity) and R-10 (Vitamin A dose bands) are
        unresolved. If a retrieved row is in one of those groups, the
        generator must see the competing rows and be told they disagree,
        otherwise it will present whichever one ranked first as the answer.
        SETTLED groups are not expanded: R-1 already chose.
        """
        if not config.EXPAND_OPEN_CONFLICTS:
            return units

        limit = config.MAX_CONFLICT_SIBLINGS
        if limit is not None and limit <= 0:
            return units

        present = {unit.unit_id for unit in units}
        additions = []

        for unit in list(units):
            if limit is not None and len(additions) >= limit:
                break

            group = unit.metadata.get("conflict_group")
            if not group or not unit.metadata.get("unresolved_register_item"):
                continue

            for member_id in self._conflict_members.get(group, []):
                if limit is not None and len(additions) >= limit:
                    break
                if member_id in present:
                    continue

                text, meta = self.by_id[member_id]
                additions.append(
                    RetrievedUnit(
                        unit_id=member_id,
                        text=text,
                        metadata=meta,
                        is_conflict_expansion=True,
                    )
                )
                present.add(member_id)

        return units + additions

    # --------------------------------------------------
    # DIAGNOSTIC: THE FULL CANDIDATE POOL
    # --------------------------------------------------

    def candidate_pool(
        self, query, candidate_k=None, use_reranker=None, rerank_mode=None
    ):
        """Return the fused/reranked candidate pool BEFORE top_k selection.

        retrieve() returns what the generator saw, which cannot distinguish
        "the right row was never a candidate" from "the right row was a
        candidate and lost". Those have opposite fixes -- index/query
        construction versus ranking -- so the audit needs the pool itself.
        Nothing here changes selection; it is the same computation, stopped
        one step earlier.
        """
        candidate_k = candidate_k or config.CANDIDATE_K

        query = str(query).strip()
        if not query:
            raise ValueError("Empty query.")

        vector_hits = self.vector_search(query, candidate_k)
        bm25_hits = self.bm25_search(query, candidate_k)
        fused = self.fuse(vector_hits, bm25_hits, candidate_k)
        similarity = dict(vector_hits)

        # Provenance of the ORIGINAL query is what a reviewer wants in the
        # record; the expanded phrasings only affect the fusion score.
        vector_rank = {}
        bm25_rank = {}
        if queries:
            first = 0
            if mode in ("vector", "hybrid"):
                vector_rank = {
                    unit_id: rank
                    for rank, (unit_id, _) in enumerate(rank_lists[first], start=1)
                }
                first += 1
            if mode in ("bm25", "hybrid") and len(rank_lists) > first:
                bm25_rank = {
                    unit_id: rank
                    for rank, unit_id in enumerate(rank_lists[first], start=1)
                }

        candidates = []
        for order, (unit_id, score) in enumerate(fused):
            text, meta = self.by_id[unit_id]
            candidates.append(
                RetrievedUnit(
                    unit_id=unit_id,
                    text=text,
                    metadata=meta,
                    vector_rank=vector_rank.get(unit_id),
                    bm25_rank=bm25_rank.get(unit_id),
                    fusion_score=score,
                    similarity=similarity.get(unit_id),
                    order=order,
                )
            )

        reranker_enabled = (
            self.use_reranker if use_reranker is None else use_reranker
        )
        candidates = apply_rerank(
            query,
            candidates,
            rerank_fn=(
                (lambda units: self.rerank(query, units))
                if reranker_enabled and self.reranker else None
            ),
            mode=rerank_mode,
        )

        for position, unit in enumerate(candidates, start=1):
            unit.order = position

        return candidates

    def describe_pool(
        self, query, candidate_k=None, keywords=(), rerank_mode=None
    ):
        """Pool as plain dicts, plus where the keyword-matching rows landed.

        keywords lets a reviewer ask "is the dehydration row even in here?"
        without reading 20 passages: any row whose text contains every
        keyword in a group is reported with its rank, or reported absent.
        """
        pool = self.candidate_pool(
            query, candidate_k=candidate_k, rerank_mode=rerank_mode
        )
        needle_groups = [[word.lower() for word in group] for group in keywords]

        rows = []
        for unit in pool:
            record = unit.as_record()
            record["candidate_rank"] = unit.order
            record.pop("text", None)
            rows.append(record)

        matches = []
        for group in needle_groups:
            hits = [
                unit for unit in pool
                if all(word in unit.text.lower() for word in group)
            ]
            matches.append({
                "keywords": group,
                "found": bool(hits),
                "ranks": [unit.order for unit in hits],
                "unit_ids": [unit.unit_id for unit in hits],
                "in_top_k": [
                    unit.unit_id for unit in hits
                    if unit.order <= config.TOP_K
                ],
            })

        return {"pool": rows, "keyword_matches": matches}


    # --------------------------------------------------
    # EVIDENCE SELECTION: MMR
    # --------------------------------------------------

    def _mmr_select(self, candidates, top_k, lambda_=None):
        """Pick complementary evidence instead of near-duplicates.

        Sibling rows and reworded criteria are highly similar to one another,
        so a pure relevance window can spend three of five slots saying the
        same thing. MMR trades a little relevance for coverage.

        Relevance comes from rank position rather than the reranker's score:
        those scores are not comparable between queries (they sat in a -1 to -8
        band on this corpus), and MMR only needs a monotone preference.
        """
        import numpy as np

        if len(candidates) <= top_k:
            return list(candidates)

        lambda_ = config.MMR_LAMBDA if lambda_ is None else lambda_

        rows = [
            self.row_of.get(unit.unit_id) for unit in candidates
        ]
        vectors = np.asarray(
            [self.embeddings[row] if row is not None else None for row in rows]
        )

        relevance = 1.0 / (1.0 + np.arange(len(candidates)))

        chosen = []
        remaining = list(range(len(candidates)))

        while remaining and len(chosen) < top_k:
            best_index = None
            best_score = None
            for index in remaining:
                redundancy = 0.0
                if chosen and vectors[index] is not None:
                    similarity = np.asarray(
                        [float(vectors[index] @ vectors[other])
                         for other in chosen if vectors[other] is not None]
                    )
                    if similarity.size:
                        redundancy = float(similarity.max())
                score = lambda_ * relevance[index] - (1 - lambda_) * redundancy
                if best_score is None or score > best_score:
                    best_score = score
                    best_index = index
            chosen.append(best_index)
            remaining.remove(best_index)

        return [candidates[index] for index in chosen]

    # --------------------------------------------------
    # PARENT-CHILD CONTEXT
    # --------------------------------------------------

    def _is_parent_block(self, unit_id):
        """A chapter overview. Kept out of the candidate race in attach mode.

        A parent is context, not evidence: it carries no decision row, and
        letting it compete is exactly what buried its own rows in the audited
        run. In "compete" mode it stays in the pool.
        """
        if config.PARENT_CONTEXT_MODE != "attach":
            return False
        entry = self.by_id.get(unit_id)
        if not entry:
            return False
        return entry[1].get("block_type") == "chapter_context"

    def _parent_unit(self, unit):
        """The chapter overview a decision row belongs to, or None."""
        chapter = unit.metadata.get("chapter_id")
        variant = unit.metadata.get("variant") or "base"
        if not chapter:
            return None
        parent_id = f"{chapter}::{variant}::context"
        entry = self.by_id.get(parent_id)
        if not entry:
            return None

        text, meta = entry
        trimmed, truncated = truncate_to_tokens(
            text, config.PARENT_CONTEXT_MAX_TOKENS
        )

        return RetrievedUnit(
            unit_id=parent_id,
            text=trimmed,
            metadata=dict(meta),
            is_conflict_expansion=False,
            is_parent_context=True,
            parent_of=[unit.unit_id],
            parent_truncated=truncated,
        )

    def _attach_parent_context(self, units, limit=None, enabled=None):
        """Append the parent section of the rows that were selected.

        One parent per distinct chapter, capped, and never the parent of a
        conflict sibling -- the sibling is there to disagree, and hanging it
        under a section heading would present the disagreement as settled.
        """
        if enabled is None:
            enabled = config.PARENT_CONTEXT_MODE == "attach"
        if not enabled:
            return units

        limit = (
            config.PARENT_CONTEXT_MAX_CHAPTERS if limit is None else limit
        )
        if limit <= 0:
            return units

        parents = []
        seen = set()

        for unit in units:
            if unit.is_conflict_expansion or unit.is_parent_context:
                continue
            parent = self._parent_unit(unit)
            if parent is None:
                continue
            if parent.unit_id in seen:
                for existing in parents:
                    if existing.unit_id == parent.unit_id:
                        existing.parent_of.append(unit.unit_id)
                continue
            if len(parents) >= limit:
                continue
            seen.add(parent.unit_id)
            parents.append(parent)

        return units + parents

    # --------------------------------------------------
    # PUBLIC ENTRY POINT
    # --------------------------------------------------

    def _select(self, candidates, top_k):
        """Take the first top_k candidates, capped on chapter overviews.

        Reranking is a global sort, so without this the window fills with the
        units that are easiest to score highly rather than the units that
        answer the question. See config.MAX_CONTEXT_UNITS for the measurement
        behind the cap. Anything held back is only re-admitted if there are not
        enough decision rows to fill the window, so the window is always full.
        """
        limit = config.MAX_CONTEXT_UNITS

        # A chapter overview carries no decision row and costs 700-900 tokens,
        # yet it is the easiest thing in the corpus to score highly against any
        # query from its own chapter. Demoting it to a second tier means the
        # window fills with rows that can actually answer, and the overview is
        # only admitted for orientation if a slot is genuinely spare. This is a
        # reordering, not a filter, so MAX_CONTEXT_UNITS still governs how many
        # are allowed in.
        if config.DEMOTE_CHAPTER_CONTEXT:
            candidates = sorted(
                candidates,
                key=lambda unit: (unit.block_type == "chapter_context",),
            )

        selected = []
        held = []

        for unit in candidates:
            if len(selected) == top_k:
                break
            if unit.block_type == "chapter_context":
                already = sum(
                    1 for chosen in selected
                    if chosen.block_type == "chapter_context"
                )
                if already >= limit:
                    held.append(unit)
                    continue
            selected.append(unit)

        for unit in held:
            if len(selected) == top_k:
                break
            selected.append(unit)

        return selected

    def retrieve(
        self,
        query,
        top_k=None,
        candidate_k=None,
        use_reranker=None,
        mode="hybrid",
        expand_conflicts=None,
        rerank_mode=None,
        multi_query=None,
        parent_context=None,
    ):
        """mode is 'hybrid', 'vector' or 'bm25'.

        The single-retriever modes exist so retrieval_eval.py can ablate:
        the claim that hybrid beats vector-only should be measured on this
        corpus, not assumed.
        """
        top_k = top_k or config.TOP_K
        candidate_k = candidate_k or config.CANDIDATE_K

        query = str(query).strip()
        if not query:
            raise ValueError("Empty query.")

        # Controlled multi-query retrieval. The original query is first and is
        # the only one the model ever sees; the rest are clinically equivalent
        # phrasings fused through RRF, so agreement between phrasings moves a
        # unit up rather than letting any one phrasing decide.
        queries = expand_queries(query, enabled=multi_query)

        rank_lists = []
        similarity = {}

        for variant in queries:
            if mode in ("vector", "hybrid"):
                vector_hits = self.vector_search(variant, candidate_k)
                rank_lists.append(vector_hits)
                similarity.update(dict(vector_hits))
            if mode in ("bm25", "hybrid"):
                rank_lists.append(self.bm25_search(variant, candidate_k))
            if mode not in ("vector", "bm25", "hybrid"):
                raise ValueError(f"Unknown mode: {mode}")

        fused = self.fuse_many(rank_lists, candidate_k)
        # Parent overviews are context, not candidates: in attach mode they are
        # removed here and re-attached to whatever rows win, which is the whole
        # point of parent-child retrieval.
        fused = [
            (unit_id, score) for unit_id, score in fused
            if not self._is_parent_block(unit_id)
        ][:candidate_k]

        # Provenance of the ORIGINAL query is what a reviewer wants in the
        # record; the expanded phrasings only affect the fusion score.
        vector_rank = {}
        bm25_rank = {}
        if queries:
            first = 0
            if mode in ("vector", "hybrid"):
                vector_rank = {
                    unit_id: rank
                    for rank, (unit_id, _) in enumerate(rank_lists[first], start=1)
                }
                first += 1
            if mode in ("bm25", "hybrid") and len(rank_lists) > first:
                bm25_rank = {
                    unit_id: rank
                    for rank, unit_id in enumerate(rank_lists[first], start=1)
                }

        candidates = []
        for order, (unit_id, score) in enumerate(fused):
            text, meta = self.by_id[unit_id]
            candidates.append(
                RetrievedUnit(
                    unit_id=unit_id,
                    text=text,
                    metadata=meta,
                    vector_rank=vector_rank.get(unit_id),
                    bm25_rank=bm25_rank.get(unit_id),
                    fusion_score=score,
                    similarity=similarity.get(unit_id),
                    order=order,
                )
            )

        reranker_enabled = (
            self.use_reranker if use_reranker is None else use_reranker
        )

        # The cross-encoder's authority is a policy, not a boolean: see
        # config.RERANK_MODE and ranking.apply_rerank. When it is "off" the
        # fused order stands and nothing below is even loaded.
        candidates = apply_rerank(
            query,
            candidates,
            rerank_fn=(
                (lambda units: self.rerank(query, units))
                if reranker_enabled and self.reranker else None
            ),
            mode=rerank_mode,
        )

        if config.MMR_ENABLED:
            selected = self._mmr_select(candidates, top_k)
        else:
            selected = self._select(candidates, top_k)

        for position, unit in enumerate(selected, start=1):
            unit.order = position

        if expand_conflicts is False:
            return self._attach_parent_context(selected, enabled=parent_context)

        return self._attach_parent_context(
            self._expand_open_conflicts(selected), enabled=parent_context
        )


# --------------------------------------------------
# PROCESS-LEVEL CACHE
# --------------------------------------------------

_RETRIEVER = None


def get_retriever(use_reranker=None, force_reranker=False):
    """Load once per process. Reloading a model per query is the single
    biggest latency cost on CPU."""
    global _RETRIEVER
    if _RETRIEVER is None:
        _RETRIEVER = HybridRetriever(
            use_reranker=use_reranker, force_reranker=force_reranker
        )
    return _RETRIEVER


def retrieve(question, top_k=None):
    return get_retriever().retrieve(question, top_k=top_k)


# --------------------------------------------------
# MANUAL INSPECTION
# --------------------------------------------------

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("question", nargs="?", default=None)
    parser.add_argument("--no-rerank", action="store_true")
    parser.add_argument("--top-k", type=int, default=config.TOP_K)
    args = parser.parse_args()

    question = args.question or input("\nClinical question: ").strip()
    if not question:
        print("No question entered.")
        return

    results = retrieve(question, top_k=args.top_k)

    print("\nCHEW STANDING ORDERS - HYBRID RETRIEVAL")
    print("=" * 62)
    print(f"Query: {question}")
    print(f"Reranker: {'on' if not args.no_rerank else 'off'}")
    print(f"Top {len(results)} units")
    print("=" * 62)

    for rank, unit in enumerate(results, start=1):
        label = "CONFLICT SIBLING" if unit.is_conflict_expansion else f"RESULT {rank}"

        print(f"\n{label}")
        print("-" * 62)
        print(f"Unit:      {unit.unit_id}")
        print(f"Type:      {unit.block_type}")
        print(f"Page:      {unit.page}")
        print(f"Severity:  {unit.metadata.get('severity_raw')}")
        print(f"Referral:  {unit.metadata.get('referral_modality')}")
        if unit.metadata.get("dose_unresolved"):
            print("Dose:      NOT STATED IN SOURCE")
        if unit.metadata.get("conflict_group"):
            print(
                f"Conflict:  {unit.metadata['conflict_group']} "
                f"(register {unit.metadata.get('unresolved_register_item')})"
            )

        similarity = (
            unit.similarity if unit.similarity is None else round(unit.similarity, 4)
        )
        print(
            f"Ranks:     vector={unit.vector_rank} bm25={unit.bm25_rank} "
            f"similarity={similarity}"
        )

        if unit.rerank_score is not None:
            print(f"Rerank:    {unit.rerank_score:.4f}")

        print("\n" + unit.text)


if __name__ == "__main__":
    main()
