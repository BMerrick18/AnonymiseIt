from collections.abc import Callable

from anonymise_it.detect import detect
from anonymise_it.paste_limit import TOKEN_LIMIT, paste_token_count
from anonymise_it.replace.placeholders import replace_spans, replacement_list

Detector = Callable[[str], list[dict[str, int | str]]]

ANONYMISED = "anonymised"
TOO_LONG = "too_long"


# Rejects a paste over the token limit, then replaces identifiers with placeholders.
def anonymise(
    paste: str,
    detector: Detector = detect,
) -> dict[str, str | int | list[dict[str, str]]]:
    token_count = paste_token_count(paste)
    if token_count > TOKEN_LIMIT:
        return {
            "type": TOO_LONG,
            "token_count": token_count,
            "token_limit": TOKEN_LIMIT,
        }
    spans = detector(paste)
    return {
        "type": ANONYMISED,
        "text": replace_spans(paste, spans),
        "replacements": replacement_list(spans),
    }
