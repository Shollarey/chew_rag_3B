"""Token counting and truncation, shared by retrieval and prompt assembly.

The audited run sized the prompt with len(text) / 3.5. That is a guess: it
over-counts clinical shorthand (doses, abbreviations) and under-counts dense
prose, and either error is invisible in the output. Where a real tokenizer is
installed it is used instead, and the counter that produced a number is
recorded on the record so an estimate is never mistaken for a measurement.

cl100k_base is not qwen2.5's tokenizer, so it is still a proxy -- a closer one
than characters, and a tokenizer that can be swapped by installing the model's
own encoding. Nothing here needs a network once tiktoken is installed.
"""

import config

CHARS_PER_TOKEN = 3.5

_ENCODER = None
_ENCODER_NAME = None

if getattr(config, "TOKENIZER", "auto") != "estimate":
    try:
        import tiktoken

        _ENCODER = tiktoken.get_encoding(
            getattr(config, "TOKENIZER", "auto")
            if getattr(config, "TOKENIZER", "auto") not in (None, "auto")
            else "cl100k_base"
        )
        _ENCODER_NAME = _ENCODER.name
    except Exception:
        _ENCODER = None
        _ENCODER_NAME = None


def counter_name():
    return _ENCODER_NAME or f"chars/{CHARS_PER_TOKEN}"


def count_tokens(text):
    """Tokens in `text`, by the best counter available."""
    if not text:
        return 0
    if _ENCODER is not None:
        return len(_ENCODER.encode(str(text), disallowed_special=()))
    return int(len(str(text)) / CHARS_PER_TOKEN) + 1


# The audited runs used this name and this arithmetic. Kept as an alias so
# older call sites and saved records stay comparable.
estimate_tokens = count_tokens


def truncate_to_tokens(text, limit):
    """Cut `text` to at most `limit` tokens, on a line boundary where possible.

    Used for parent context, which is orientation: half a section heading is
    worse than none, so the cut backs off to the last complete line.
    """
    text = str(text)
    if count_tokens(text) <= limit:
        return text, False

    if _ENCODER is not None:
        tokens = _ENCODER.encode(text, disallowed_special=())
        cut = _ENCODER.decode(tokens[:limit])
    else:
        cut = text[: int(limit * CHARS_PER_TOKEN)]

    newline = cut.rfind("\n")
    if newline > len(cut) // 2:
        cut = cut[:newline]

    return cut.rstrip(), True
