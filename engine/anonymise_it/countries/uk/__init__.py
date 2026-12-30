from anonymise_it.countries.uk.cards import find_card_spans
from anonymise_it.countries.uk.emails import find_email_spans
from anonymise_it.countries.uk.ips import find_ip_spans
from anonymise_it.countries.uk.nhs_numbers import find_nhs_number_spans
from anonymise_it.countries.uk.ni_numbers import find_ni_number_spans
from anonymise_it.countries.uk.phones import find_phone_spans
from anonymise_it.countries.uk.postcodes import find_postcode_spans
from anonymise_it.countries.uk.urls import find_url_spans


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


# How many paste characters a span covers.
def span_length(span: dict[str, int | str]) -> int:
    return int(span["end"]) - int(span["start"])


# Drops spans that overlap a longer span.
def spans_outside_longer(
    longer_candidates: list[dict[str, int | str]],
    other_spans: list[dict[str, int | str]],
) -> list[dict[str, int | str]]:
    kept: list[dict[str, int | str]] = []
    for other_span in other_spans:
        covered_by_longer = False
        for candidate in longer_candidates:
            if spans_overlap(other_span, candidate) and span_length(
                candidate
            ) > span_length(other_span):
                covered_by_longer = True
                break
        if not covered_by_longer:
            kept.append(other_span)
    return kept


# Drops spans that overlap a span of the same or greater length.
def spans_outside_longer_or_equal(
    winning_candidates: list[dict[str, int | str]],
    other_spans: list[dict[str, int | str]],
) -> list[dict[str, int | str]]:
    kept: list[dict[str, int | str]] = []
    for other_span in other_spans:
        covered_by_winner = False
        for candidate in winning_candidates:
            if spans_overlap(other_span, candidate) and span_length(
                candidate
            ) >= span_length(other_span):
                covered_by_winner = True
                break
        if not covered_by_winner:
            kept.append(other_span)
    return kept


# Finds identifier spans from the UK rules that exist so far.
def find_uk_rule_spans(paste: str) -> list[dict[str, int | str]]:
    email_spans = find_email_spans(paste)
    postcode_spans = find_postcode_spans(paste)
    phone_spans = find_phone_spans(paste)
    ni_number_spans = find_ni_number_spans(paste)
    nhs_number_spans = find_nhs_number_spans(paste)
    url_spans = find_url_spans(paste)
    ip_spans = find_ip_spans(paste)
    card_spans = find_card_spans(paste)

    # A longer URL beats an email. An email of the same or greater length beats a URL.
    kept_email_spans = spans_outside_longer(url_spans, email_spans)
    kept_url_spans = spans_outside(kept_email_spans, url_spans)
    kept_email_and_url_spans = kept_email_spans + kept_url_spans

    # Emails and URLs beat postcodes, phones, National Insurance numbers, NHS numbers, IPs, and cards.
    kept_postcode_spans = spans_outside(kept_email_and_url_spans, postcode_spans)
    kept_ni_number_spans = spans_outside(kept_email_and_url_spans, ni_number_spans)
    kept_nhs_number_spans = spans_outside(
        kept_email_and_url_spans, nhs_number_spans
    )
    ip_spans_outside_emails_and_urls = spans_outside(
        kept_email_and_url_spans, ip_spans
    )
    # A longer IPv6 writing beats an IPv4 match on the same characters.
    kept_ip_spans = spans_outside_longer(
        ip_spans_outside_emails_and_urls, ip_spans_outside_emails_and_urls
    )
    phone_spans_outside_emails_and_urls = spans_outside(
        kept_email_and_url_spans, phone_spans
    )
    # An NHS number beats a phone number that covers the same digits.
    kept_phone_spans = spans_outside(
        kept_nhs_number_spans, phone_spans_outside_emails_and_urls
    )
    kept_card_spans = spans_outside(kept_email_and_url_spans, card_spans)
    # A longer phone, or a phone of the same length, beats a card.
    kept_card_spans = spans_outside_longer_or_equal(
        kept_phone_spans, kept_card_spans
    )
    # A longer card beats a phone.
    kept_phone_spans = spans_outside_longer(kept_card_spans, kept_phone_spans)
    # A longer NHS number, or an NHS number of the same length, beats a card.
    kept_card_spans = spans_outside_longer_or_equal(
        kept_nhs_number_spans, kept_card_spans
    )
    # A longer card beats an NHS number.
    kept_nhs_number_spans = spans_outside_longer(
        kept_card_spans, kept_nhs_number_spans
    )

    return (
        kept_email_spans
        + kept_postcode_spans
        + kept_phone_spans
        + kept_ni_number_spans
        + kept_nhs_number_spans
        + kept_url_spans
        + kept_ip_spans
        + kept_card_spans
    )
