import re

POSTCODE_LABEL = "POSTCODE"
POSTCODE_PATTERN = re.compile(
    r"\b(?:GIR ?0AA|[A-Z]{1,2}\d[A-Z\d]? ?\d[A-Z]{2})\b",
    re.IGNORECASE,
)


# Finds UK postcodes in the paste and returns their spans.
def find_postcode_spans(paste: str) -> list[dict[str, int | str]]:
    spans: list[dict[str, int | str]] = []
    for match in POSTCODE_PATTERN.finditer(paste):
        spans.append(
            {
                "start": match.start(),
                "end": match.end(),
                "label": POSTCODE_LABEL,
                "text": match.group(),
            }
        )
    return spans
