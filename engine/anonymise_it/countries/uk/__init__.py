from anonymise_it.countries.uk.cards import find_card_spans
from anonymise_it.countries.uk.emails import find_email_spans
from anonymise_it.countries.uk.ips import find_ip_spans
from anonymise_it.countries.uk.nhs_numbers import find_nhs_number_spans
from anonymise_it.countries.uk.ni_numbers import find_ni_number_spans
from anonymise_it.countries.uk.phones import find_phone_spans
from anonymise_it.countries.uk.postcodes import find_postcode_spans
from anonymise_it.countries.uk.urls import find_url_spans

# Same-length UK-rule win order. A higher number wins.
SAME_LENGTH_WIN_ORDER = {
    "EMAIL": 8,
    "URL": 7,
    "NHS_NUMBER": 6,
    "PHONE": 5,
    "CARD": 4,
    "IP": 3,
    "POSTCODE": 2,
    "NI_NUMBER": 1,
}


# How many paste characters a span covers.
def span_length(span: dict[str, int | str]) -> int:
    return int(span["end"]) - int(span["start"])


# True when the challenger should supply the label for a combined stretch.
def span_beats(
    challenger: dict[str, int | str],
    current: dict[str, int | str],
) -> bool:
    challenger_length = span_length(challenger)
    current_length = span_length(current)
    if challenger_length != current_length:
        return challenger_length > current_length
    challenger_rank = SAME_LENGTH_WIN_ORDER[str(challenger["label"])]
    current_rank = SAME_LENGTH_WIN_ORDER[str(current["label"])]
    return challenger_rank > current_rank


# Picks the winning span in one overlapping group.
def winning_span(
    group: list[dict[str, int | str]],
) -> dict[str, int | str]:
    winner = group[0]
    for span in group[1:]:
        if span_beats(span, winner):
            winner = span
    return winner


# Groups spans that share characters, including chains of overlaps.
def overlapping_groups(
    spans: list[dict[str, int | str]],
) -> list[list[dict[str, int | str]]]:
    ordered_spans = sorted(
        spans,
        key=lambda span: (int(span["start"]), int(span["end"])),
    )
    groups: list[list[dict[str, int | str]]] = []
    current_group: list[dict[str, int | str]] = []
    current_end = -1
    for span in ordered_spans:
        start = int(span["start"])
        end = int(span["end"])
        if current_group and start < current_end:
            current_group.append(span)
            current_end = max(current_end, end)
            continue
        if current_group:
            groups.append(current_group)
        current_group = [span]
        current_end = end
    if current_group:
        groups.append(current_group)
    return groups


# Builds one combined-stretch span from an overlapping group.
def combined_stretch_span(
    paste: str,
    group: list[dict[str, int | str]],
) -> dict[str, int | str]:
    start = min(int(span["start"]) for span in group)
    end = max(int(span["end"]) for span in group)
    winner = winning_span(group)
    return {
        "start": start,
        "end": end,
        "label": winner["label"],
        "text": paste[start:end],
    }


# Collects every UK-rule span before overlap merging.
def find_raw_uk_rule_spans(paste: str) -> list[dict[str, int | str]]:
    return (
        find_email_spans(paste)
        + find_postcode_spans(paste)
        + find_phone_spans(paste)
        + find_ni_number_spans(paste)
        + find_nhs_number_spans(paste)
        + find_url_spans(paste)
        + find_ip_spans(paste)
        + find_card_spans(paste)
    )


# Finds identifier spans from the UK rules, then merges overlaps into combined stretches.
def find_uk_rule_spans(paste: str) -> list[dict[str, int | str]]:
    raw_spans = find_raw_uk_rule_spans(paste)
    return [
        combined_stretch_span(paste, group)
        for group in overlapping_groups(raw_spans)
    ]
