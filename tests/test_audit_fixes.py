"""Checks for the fixes made after the 32-vignette arm audit.

Runs with no models, no index and no Ollama:

    python tests/test_audit_fixes.py

Every case is taken from something the audited run actually produced, so a
failure here means one of the four fixes regressed.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import config
from context_assembly import assemble_context, estimate_tokens
from query_expansion import expand_queries
from ranking import apply_rerank
from tokens import count_tokens, truncate_to_tokens
from responses import canonicalise_unit_id, check_evidence


PASSED = []
FAILED = []


def check(name, condition, detail=""):
    if condition:
        PASSED.append(name)
        print(f"  ok   {name}")
    else:
        FAILED.append(name)
        print(f"  FAIL {name} {detail}")


# --------------------------------------------------
# FAKE UNITS
# --------------------------------------------------

class Unit:
    def __init__(self, unit_id, block_type="row", conflict=False, chars=400):
        self.unit_id = unit_id
        self.metadata = {
            "block_type": block_type,
            "chapter_id": unit_id.split("::")[0],
            "row_id": unit_id.split("::")[2] if len(unit_id.split("::")) > 2 else None,
            "page_start": 12,
        }
        self.text = "criterion of the row. " * (chars // 22)
        self.is_conflict_expansion = conflict

    @property
    def block_type(self):
        return self.metadata.get("block_type")


# --------------------------------------------------
# 1. EVIDENCE IDS
# --------------------------------------------------

VALID = [
    "2.3::base::row1::i",
    "2.3::base::row2::ii",
    "2.6::base::row1::I",
    "2.14::base::row3::III",
    "2.8::base::row1::i",
]

print("\nEvidence id repair")
check(
    "exact id is left alone",
    canonicalise_unit_id("2.3::base::row1::i", VALID) == ("2.3::base::row1::i", "exact"),
)
check(
    "wrong case resolves",
    canonicalise_unit_id("2.8::base::row1::I", VALID)[0] == "2.8::base::row1::i",
)
check(
    "dropped variant resolves",
    canonicalise_unit_id("2.3::row1::I", VALID)[0] == "2.3::base::row1::i",
)
check(
    "row id fused into the variant slot resolves",
    canonicalise_unit_id("2.3::rowII::I", VALID)[0] == "2.3::base::row2::ii",
)
check(
    "trailing chapter title is ignored",
    canonicalise_unit_id("2.6::row I::I::Chapter 2.6 DIARRHOEA", VALID)[0]
    == "2.6::base::row1::I",
)
check(
    "invented id does not resolve",
    canonicalise_unit_id("1.1::base::row1::I", VALID)[0] is None,
)
check(
    "garbage does not resolve",
    canonicalise_unit_id("no idea", VALID)[0] is None,
)


# --------------------------------------------------
# 2. EVIDENCE CHECK
# --------------------------------------------------

print("\nEvidence check")
parsed = {
    "evidence": [
        "2.3::base::row1::i",
        "2.3::rowII::I",
        "1.1::base::row1::I",
        "5.5::base::row2::ii",
    ]
}
result = check_evidence(parsed, VALID)
check("counts every entry", result["total"] == 4, result)
check("resolves the repairable ones", result["resolved"] == 2, result)
check("counts the exact match separately", result["exact"] == 1, result)
check(
    "reports the invented ids",
    result["unmatched"] == ["1.1::base::row1::I", "5.5::base::row2::ii"],
    result,
)
check("an id not in the prompt is not in_context", result["not_in_context"] == [], result)
check(
    "a real id that was not retrieved is a provenance problem, not junk",
    check_evidence(
        {"evidence": ["2.14::base::row3::III"]}, VALID[:2], corpus_unit_ids=VALID
    )["not_in_context"]
    == ["2.14::base::row3::III"],
)
check("missing evidence key is handled", check_evidence({}, VALID)["total"] == 0)
check("string evidence is split", check_evidence({"evidence": "2.3::base::row1::i, garbage"}, VALID)["total"] == 2)


# --------------------------------------------------
# 3. BUDGET-AWARE ASSEMBLY
# --------------------------------------------------

print("\nAssembly budget")
units = [
    Unit("2.1::base::row1::i", chars=1200),
    Unit("2.1::base::context", block_type="chapter_context", chars=3000),
    Unit("2.1::base::row2::ii", chars=1200),
    Unit("2.1::base::row3::iii", conflict=True, chars=1200),
]

full, dropped = assemble_context(units, budget_tokens=None)
check("no budget drops nothing", dropped == [] and len(full) > 0, dropped)

constraint = estimate_tokens(full) // 2
trimmed, dropped = assemble_context(units, budget_tokens=constraint)
check("over budget actually trims", dropped != [], dropped)
check(
    "the chapter overview is sacrificed first",
    all("context" in unit_id for unit_id in dropped[:1]),
    dropped,
)
check(
    "the budget is respected",
    estimate_tokens(trimmed) <= constraint,
    (estimate_tokens(trimmed), constraint),
)
check("something always survives", trimmed.strip() != "")

survived = assemble_context(units[:1], budget_tokens=1)[0]
check("one passage is never dropped to nothing", survived.strip() != "")


# --------------------------------------------------
# 4. CONTROLLED QUERY EXPANSION
# --------------------------------------------------

print("\nQuery expansion")

q = "An 11-month-old with watery stools and lower chest in-drawing, RR 56/min."
variants = expand_queries(q)
check("the original query stays first", variants[0] == q)
check("a positive finding expands", len(variants) > 1, variants)
check(
    "the expansion matches the guideline's wording",
    any("lower chest wall indrawing" in v for v in variants[1:]),
    variants[1:],
)
check(
    "the cap is respected",
    len(variants) <= config.MULTI_QUERY_MAX_QUERIES,
    len(variants),
)
check(
    "no variant invents a numeric finding",
    all("56" in v for v in variants),
    variants,
)

negated = "A 24-month-old, MUAC 11.2 cm. No oedema. Temperature 38.6 C."
neg_variants = expand_queries(negated)
check(
    "a negated finding does not expand",
    not any("kwashiorkor" in v for v in neg_variants),
    neg_variants,
)
check(
    "an unrelated positive finding still expands",
    any("marasmic" in v for v in neg_variants),
    neg_variants,
)

check(
    "a vignette with nothing to expand returns one query",
    len(expand_queries("A child with a mild rash for one day.")) == 1,
)

off = expand_queries(q, limit=1)
check("limit=1 disables expansion", off == [q])


# --------------------------------------------------
# 5. PARENT SECTION RENDERING
# --------------------------------------------------

print("\nParent section")

class Parent(Unit):
    def __init__(self, unit_id, chars=400):
        super().__init__(unit_id, block_type="chapter_context", chars=chars)
        self.is_parent_context = True
        self.parent_of = ["2.3::base::row1::I"]
        self.parent_truncated = False


parents = [Unit("2.3::base::row1::I", chars=400), Parent("2.3::base::context")]
context, dropped = assemble_context(parents, budget_tokens=None)
check("the parent is rendered under its own header", "[PARENT SECTION" in context)
check(
    "the parent is labelled as orientation, not findings",
    "not this patient's findings" in context,
)
check("the parent names the row it belongs to", "2.3::base::row1::I" in context)

context, dropped = assemble_context(parents, budget_tokens=count_tokens(context) // 2)
check(
    "the parent is sacrificed before the decision row",
    dropped and "context" in dropped[0],
    dropped,
)

# A parent that does not fit whole should shrink rather than vanish.
big = [Unit("2.3::base::row1::I", chars=400), Parent("2.3::base::context", chars=3000)]
whole, _ = assemble_context(list(big), budget_tokens=None)
pressured, dropped_here = assemble_context(
    list(big), budget_tokens=estimate_tokens(whole) - 80
)
check(
    "a parent is trimmed before it is dropped",
    "[PARENT SECTION" in pressured and dropped_here == [],
    dropped_here,
)
check(
    "the trimmed parent says so",
    "truncated for length" in pressured,
    pressured[-140:],
)
check(
    "the decision row survives the squeeze",
    "2.3::base::row1::I" in pressured,
)
check(
    "the squeeze respects the budget",
    estimate_tokens(pressured) <= estimate_tokens(whole) - 80,
    estimate_tokens(pressured),
)

long_text = "line one\n" * 400
trimmed, was_truncated = truncate_to_tokens(long_text, 50)
check("truncation reports itself", was_truncated)
check("truncation respects the limit", count_tokens(trimmed) <= 50, count_tokens(trimmed))
check("truncation cuts on a line boundary", trimmed.endswith("line one"), trimmed[-20:])


# --------------------------------------------------
# 4. RERANK AUTHORITY
# --------------------------------------------------

class Scored:
    """A candidate with a fusion position and a rerank score."""

    def __init__(self, unit_id, order, rerank_score):
        self.unit_id = unit_id
        self.order = order
        self.rerank_score = rerank_score


def rerank_by_score(units):
    return sorted(units, key=lambda unit: unit.rerank_score, reverse=True)


def pool(fusion):
    return [Scored(uid, position, score) for position, (uid, score) in enumerate(fusion)]


print("\nRerank authority")

# Fusion order and cross-encoder scores, both read off the SRC29 dump. This is
# the vignette where fusion had the answer and the reranker buried it.
SRC29_FUSION = [
    ("2.10::base::row1::I", -6.767),
    ("2.10::base::row2::II", -6.620),
    ("2.14::base::row3::III", -4.858),
    ("2.14::base::row1::i", -5.051),
    ("2.29::base::row3::iii", -6.166),
    ("2.11::base::row4::IV", -6.371),
    ("2.20::numbered_revision::row12::XII", -5.933),
]

off = apply_rerank("q", pool(SRC29_FUSION), rerank_by_score, mode="off")
check(
    "off keeps fusion order",
    [unit.unit_id for unit in off] == [uid for uid, _ in SRC29_FUSION],
    off,
)

called = []
full = apply_rerank(
    "q", pool(SRC29_FUSION), rerank_by_score, mode="full"
)
check(
    "full reproduces the audited ordering",
    full[0].unit_id == "2.14::base::row3::III"
    and all(unit.unit_id != "2.10::base::row1::I" for unit in full[:5]),
    [unit.unit_id for unit in full[:5]],
)
check(
    "full loses both malnutrition rows from the window",
    not {"2.10::base::row1::I", "2.10::base::row2::II"} & {u.unit_id for u in full[:4]},
)

narrow = apply_rerank(
    "q", pool(SRC29_FUSION), rerank_by_score, mode="window", window=4
)
check(
    "window only reorders inside the window",
    [unit.unit_id for unit in narrow[4:]] == [uid for uid, _ in SRC29_FUSION[4:]],
    narrow,
)
check(
    "window still cannot promote from outside it",
    "2.10::base::row1::I" in {unit.unit_id for unit in narrow},
)

check(
    "a missing rerank_fn falls back to fusion",
    [unit.unit_id for unit in apply_rerank("q", pool(SRC29_FUSION), None, mode="full")]
    == [uid for uid, _ in SRC29_FUSION],
)

try:
    apply_rerank("q", pool(SRC29_FUSION), rerank_by_score, mode="sideways")
except ValueError:
    check("an unknown mode is refused", True)
else:
    check("an unknown mode is refused", False)


# --------------------------------------------------
# 4. CONFIG CONTRACT
# --------------------------------------------------

print("\nConfig contract")
for name in (
    "MAX_CONFLICT_SIBLINGS",
    "DEMOTE_CHAPTER_CONTEXT",
    "BUDGET_AWARE_ASSEMBLY",
    "ASSEMBLY_SAFETY_TOKENS",
    "REQUIRE_ELIGIBILITY",
    "NORMALISE_EVIDENCE_IDS",
    "LLM_MAX_OUTPUT_TOKENS",
    "RERANK_MODE",
    "RERANK_WINDOW",
    "TOKENIZER",
    "PARENT_CONTEXT_MODE",
    "PARENT_CONTEXT_MAX_CHAPTERS",
    "PARENT_CONTEXT_MAX_TOKENS",
    "MULTI_QUERY_ENABLED",
    "MULTI_QUERY_MAX_QUERIES",
    "MMR_ENABLED",
    "MMR_LAMBDA",
):
    check(f"config.{name} exists", hasattr(config, name))

check(
    "the output allowance can fit the eligibility block",
    config.LLM_MAX_OUTPUT_TOKENS >= 640,
    config.LLM_MAX_OUTPUT_TOKENS,
)


print("\n" + "=" * 54)
print(f"{len(PASSED)} passed, {len(FAILED)} failed")
if FAILED:
    for name in FAILED:
        print(f"  failed: {name}")
    sys.exit(1)
