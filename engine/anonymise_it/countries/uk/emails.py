import re

EMAIL_LABEL = "EMAIL"
EMAIL_PATTERN = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")


# Finds email addresses in the paste and returns their spans.
def find_email_spans(paste: str) -> list[dict[str, int | str]]:
    spans: list[dict[str, int | str]] = []
    for match in EMAIL_PATTERN.finditer(paste):
        spans.append(
            {
                "start": match.start(),
                "end": match.end(),
                "label": EMAIL_LABEL,
                "text": match.group(),
            }
        )
    return spans
