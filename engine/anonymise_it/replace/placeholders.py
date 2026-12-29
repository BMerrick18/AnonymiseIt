# Builds the labelled placeholder for one identifier label.
def placeholder_for(label: str) -> str:
    return f"[{label}]"


# Remembers the placeholder already chosen for each exact original value.
def placeholders_by_original(
    spans: list[dict[str, int | str]],
) -> dict[str, str]:
    chosen: dict[str, str] = {}
    for span in sorted(spans, key=lambda item: int(item["start"])):
        original = str(span["text"])
        if original not in chosen:
            chosen[original] = placeholder_for(str(span["label"]))
    return chosen


# Builds the replacement list in left-to-right paste order.
def replacement_list(spans: list[dict[str, int | str]]) -> list[dict[str, str]]:
    chosen = placeholders_by_original(spans)
    replacements: list[dict[str, str]] = []
    for span in sorted(spans, key=lambda item: int(item["start"])):
        original = str(span["text"])
        replacements.append(
            {
                "original": original,
                "placeholder": chosen[original],
            }
        )
    return replacements


# Replaces detected spans with labelled placeholders, from right to left.
def replace_spans(
    paste: str,
    spans: list[dict[str, int | str]],
) -> str:
    chosen = placeholders_by_original(spans)
    cleaned = paste
    for span in sorted(spans, key=lambda item: int(item["start"]), reverse=True):
        start = int(span["start"])
        end = int(span["end"])
        placeholder = chosen[str(span["text"])]
        cleaned = cleaned[:start] + placeholder + cleaned[end:]
    return cleaned
