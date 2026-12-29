from anonymise_it.countries.uk.emails import find_email_spans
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


# Drops postcode spans that overlap an email span.
def postcode_spans_outside_emails(
    email_spans: list[dict[str, int | str]],
    postcode_spans: list[dict[str, int | str]],
) -> list[dict[str, int | str]]:
    kept: list[dict[str, int | str]] = []
    for postcode_span in postcode_spans:
        overlaps_email = False
        for email_span in email_spans:
            if spans_overlap(postcode_span, email_span):
                overlaps_email = True
                break
        if not overlaps_email:
            kept.append(postcode_span)
    return kept


# Finds identifier spans from the UK rules that exist so far.
def find_uk_rule_spans(paste: str) -> list[dict[str, int | str]]:
    email_spans = find_email_spans(paste)
    postcode_spans = find_postcode_spans(paste)
    return email_spans + postcode_spans_outside_emails(email_spans, postcode_spans)
