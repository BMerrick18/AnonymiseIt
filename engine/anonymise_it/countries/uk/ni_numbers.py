import re

NI_NUMBER_LABEL = "NI_NUMBER"
NI_NUMBER_PATTERN = re.compile(
    r"\b[A-Za-z]{2}[ -]?\d{2}[ -]?\d{2}[ -]?\d{2}[ -]?[A-Da-d]\b"
)


# Finds National Insurance numbers in the paste and returns their spans.
def find_ni_number_spans(paste: str) -> list[dict[str, int | str]]:
    spans: list[dict[str, int | str]] = []
    for match in NI_NUMBER_PATTERN.finditer(paste):
        spans.append(
            {
                "start": match.start(),
                "end": match.end(),
                "label": NI_NUMBER_LABEL,
                "text": match.group(),
            }
        )
    return spans
