"""Controlled query expansion for retrieval only.

The audited run's SRC19 is the case this exists for: a child with diarrhoea
and lower chest in-drawing, where the pneumonia row sits at rank 17 of 20
because the diarrhoea findings dominate the single query. The clinical facts
did not change, so no amount of reranking was going to surface it -- but a
search phrased the way the guideline phrases it might.

Two rules govern everything here.

Nothing is invented. An expansion is only generated from a phrase the vignette
already contains, and it substitutes guideline vocabulary for the vignette's
wording rather than adding findings. A child with no cough never gets a
respiratory query.

The vignette remains the source of truth. Expanded queries are used to retrieve
and fuse; the prompt still contains the original vignette and nothing else.
"""

import re

import config

# cue phrase in the vignette -> equivalent phrasings used by the standing
# orders. Keep each group tied to a phrase that actually appears in the text.
# Each entry is (pattern, [equivalent phrasings]). Patterns are deliberately
# specific rather than keyword lists: an expansion may only fire on wording the
# vignette actually contains, and the pattern swallows the qualifier so that
# "lower chest in-drawing" yields "lower chest wall indrawing", not a doubled
# "lower lower".
CUE_EXPANSIONS = [
    (
        r"\b(?:lower\s+)?chest\s+(?:in-?drawing|indrawing)\b",
        [
            "lower chest wall indrawing",
            "pneumonia classification respiratory distress",
        ],
    ),
    (
        r"\bfast breathing\b",
        [
            "raised respiratory rate pneumonia classification",
            "respiratory distress",
        ],
    ),
    (
        r"\bwatery stools?\b",
        [
            "acute diarrhoea classification dehydration",
            "diarrhoea plan a plan b plan c",
        ],
    ),
    (
        r"\bsunken eyes\b",
        ["dehydration assessment some dehydration severe dehydration"],
    ),
    (
        r"\bskin pinch\b",
        ["dehydration assessment skin turgor severe dehydration"],
    ),
    (
        r"\bswelling of (?:both\s+)?(?:feet|legs)\b",
        ["kwashiorkor nutritional oedema severe acute malnutrition"],
    ),
    (
        r"\b(?:bilateral\s+)?(?:pitting\s+)?oedema\b",
        ["nutritional oedema kwashiorkor classification"],
    ),
    (
        r"\bmuac\b",
        ["severe acute malnutrition marasmic wasting classification"],
    ),
    (
        r"\bwasted\b",
        ["severe acute malnutrition marasmic wasting classification"],
    ),
    (
        r"\bpallor\b",
        ["anaemia classification severe pallor transfusion"],
    ),
    (
        r"\bmrdt\b",
        ["malaria rapid diagnostic test result classification"],
    ),
    (
        r"\bconvulsion(?:s)?\b",
        ["convulsion management emergency treatment"],
    ),
    (
        r"\bnot exclusively breastfed\b",
        ["infant feeding malnutrition classification"],
    ),
]


_NEGATION_RE = re.compile(
    r"(?:\bno\b|\bnot\b|\bwithout\b|\bdenies\b|\babsent\b|\bnegat\w*)[^.;,]{0,18}$",
    re.IGNORECASE,
)


def _negated(text, match_start):
    """True when the cue is preceded by a negation in the same clause.

    SRC32 says "No oedema", and an unguarded expansion would have searched for
    kwashiorkor in a child whose notes rule it out. Expanded queries must not
    describe a patient who does not exist.
    """
    window = text[max(0, match_start - 26):match_start]
    return bool(_NEGATION_RE.search(window))


def expand_queries(query, limit=None, enabled=None):
    """Original query first, then clinically equivalent retrievals.

    Order matters: the caller fuses all of them, and the original is also the
    only one shown to the model.
    """
    query = str(query).strip()
    if not query:
        return []

    if enabled is None:
        enabled = getattr(config, "MULTI_QUERY_ENABLED", False)
    if not enabled:
        return [query]

    limit = int(limit if limit is not None else config.MULTI_QUERY_MAX_QUERIES)
    if limit <= 1:
        return [query]

    lowered = query.lower()
    variants = []
    anchors = {}

    for pattern, replacements in CUE_EXPANSIONS:
        match = re.search(pattern, lowered)
        if not match or _negated(lowered, match.start()):
            continue
        for replacement in replacements:
            # Substitute the cue: the rest of the vignette is unchanged, so the
            # variant describes the same patient in guideline vocabulary.
            variant = re.sub(
                pattern, replacement, query, count=1, flags=re.IGNORECASE
            )
            if variant.lower() == query.lower():
                continue
            key = re.sub(r"\s+", " ", variant.lower())
            if key in anchors:
                continue
            anchors[key] = True
            variants.append(variant)
            if len(variants) >= limit - 1:
                return [query] + variants

    return [query] + variants
