import re

URL_LABEL = "URL"
# Match a URL start only when the previous character is not an ASCII letter, digit, or underscore.
URL_PATTERN = re.compile(
    r"(?<![A-Za-z0-9_])(?:https?://|www\.)[^\s]+",
    re.IGNORECASE,
)

# Sentence and wrapping marks that always leave the end of a URL match.
ALWAYS_STRIPPED_TRAILING_MARKS = ".,;:!?}>"

# A trailing quote is wrapping only when this opener sits immediately before the URL.
OPENER_FOR_TRAILING_QUOTE = {
    '"': '"',
    "'": "'",
    "”": "“",
    "’": "‘",
}

# URL writings the rule catches. https:// is listed before http://.
URL_PREFIXES = ("https://", "http://", "www.")


# True when a trailing closer matches an opener that is still open inside the URL.
def trailing_closer_is_balanced(url: str, opener: str, closer: str) -> bool:
    inner = url[:-1]
    return inner.count(opener) > inner.count(closer)


# True when the last character is a wrapping quote for this URL.
def trailing_quote_is_wrapping(paste: str, start: int, url: str) -> bool:
    if not url or start == 0:
        return False
    opener = OPENER_FOR_TRAILING_QUOTE.get(url[-1])
    return opener is not None and paste[start - 1] == opener


# True when the last character should leave the URL match.
def trailing_mark_should_leave_url(paste: str, start: int, url: str) -> bool:
    last = url[-1]
    if last in ALWAYS_STRIPPED_TRAILING_MARKS:
        return True
    if last == ")" and not trailing_closer_is_balanced(url, "(", ")"):
        return True
    if last == "]" and not trailing_closer_is_balanced(url, "[", "]"):
        return True
    return trailing_quote_is_wrapping(paste, start, url)


# Cleans wrapping and sentence marks from the end of a URL match.
def cleaned_url(paste: str, start: int, matched_url: str) -> str:
    url = matched_url
    while url and trailing_mark_should_leave_url(paste, start, url):
        url = url[:-1]
    return url


# True when the cleaned URL still has text after https://, http://, or www.
def url_has_text_after_prefix(url: str) -> bool:
    lowered = url.lower()
    for prefix in URL_PREFIXES:
        if lowered.startswith(prefix):
            return len(url) > len(prefix)
    return False


# Finds URLs in the paste and returns their spans.
def find_url_spans(paste: str) -> list[dict[str, int | str]]:
    spans: list[dict[str, int | str]] = []
    for match in URL_PATTERN.finditer(paste):
        url = cleaned_url(paste, match.start(), match.group())
        if not url_has_text_after_prefix(url):
            continue
        spans.append(
            {
                "start": match.start(),
                "end": match.start() + len(url),
                "label": URL_LABEL,
                "text": url,
            }
        )
    return spans
