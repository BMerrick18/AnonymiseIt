from anonymise_it.countries.uk.emails import find_email_spans
from anonymise_it.countries.uk.nhs_numbers import find_nhs_number_spans
from anonymise_it.countries.uk.ni_numbers import find_ni_number_spans
from anonymise_it.countries.uk.phones import find_phone_spans
from anonymise_it.countries.uk.postcodes import find_postcode_spans


# True when the two spans cover any of the same paste characters.
def spans_overlap(
    first_span: dict[str, int | str],
    second_span: dict[str, int | str],
) -> bool:
    first_start = int(first_span["start"])
    first_end = int(first_span["end"])
    second_start = int(second_span["start"])
    second_end = int(second_span["end"])
    return first_start < second_end and second_start < first_end


# Drops spans that overlap an email span.
def spans_outside_emails(
    email_spans: list[dict[str, int | str]],
    other_spans: list[dict[str, int | str]],
) -> list[dict[str, int | str]]:
    kept: list[dict[str, int | str]] = []
    for other_span in other_spans:
        overlaps_email = False
        for email_span in email_spans:
            if spans_overlap(other_span, email_span):
                overlaps_email = True
                break
        if not overlaps_email:
            kept.append(other_span)
    return kept


# Drops spans that overlap a winning span.
def spans_outside(
    winning_spans: list[dict[str, int | str]],
    other_spans: list[dict[str, int | str]],
) -> list[dict[str, int | str]]:
    kept: list[dict[str, int | str]] = []
    for other_span in other_spans:
        overlaps_winner = False
        for winning_span in winning_spans:
            if spans_overlap(other_span, winning_span):
                overlaps_winner = True
                break
        if not overlaps_winner:
            kept.append(other_span)
    return kept


# Finds identifier spans from the UK rules that exist so far.
def find_uk_rule_spans(paste: str) -> list[dict[str, int | str]]:
    email_spans = find_email_spans(paste)
    postcode_spans = find_postcode_spans(paste)
    phone_spans = find_phone_spans(paste)
    ni_number_spans = find_ni_number_spans(paste)
    nhs_number_spans = find_nhs_number_spans(paste)
    kept_nhs_number_spans = spans_outside_emails(email_spans, nhs_number_spans)
    kept_phone_spans = spans_outside(
        kept_nhs_number_spans,
        spans_outside_emails(email_spans, phone_spans),
    )
    return (
        email_spans
        + spans_outside_emails(email_spans, postcode_spans)
        + kept_phone_spans
        + spans_outside_emails(email_spans, ni_number_spans)
        + kept_nhs_number_spans
    )
