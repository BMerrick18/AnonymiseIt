from anonymise_it.anonymise import anonymise


# Checks that a payment card number in the paste is replaced with [CARD].
def test_card_number_is_replaced_with_card_placeholder() -> None:
    result = anonymise("Card 4111111111111111 on file.")

    assert result["type"] == "anonymised"
    assert result["text"] == "Card [CARD] on file."


# Checks that anonymise returns the replacement list for the cleaned paste.
def test_anonymise_returns_the_card_replacement_list() -> None:
    result = anonymise("Card 4111111111111111 on file.")

    assert result["replacements"] == [
        {"original": "4111111111111111", "placeholder": "[CARD]"},
    ]


# Checks that the same original card number gets the same placeholder within one paste.
def test_same_card_number_gets_the_same_placeholder() -> None:
    result = anonymise("Card 4111111111111111, then 4111111111111111 again.")

    assert result["text"] == "Card [CARD], then [CARD] again."
    assert result["replacements"] == [
        {"original": "4111111111111111", "placeholder": "[CARD]"},
        {"original": "4111111111111111", "placeholder": "[CARD]"},
    ]


# Checks that a spaced payment card number is replaced with [CARD].
def test_spaced_card_number_is_replaced_with_card_placeholder() -> None:
    result = anonymise("Card 4111 1111 1111 1111 on file.")

    assert result["type"] == "anonymised"
    assert result["text"] == "Card [CARD] on file."
    assert result["replacements"] == [
        {"original": "4111 1111 1111 1111", "placeholder": "[CARD]"},
    ]


# Checks that matching is exact, so differently written card numbers stay separate originals.
def test_card_matching_is_exact() -> None:
    result = anonymise("See 4111111111111111 and 4111 1111 1111 1111.")

    assert result["text"] == "See [CARD] and [CARD]."
    assert result["replacements"] == [
        {"original": "4111111111111111", "placeholder": "[CARD]"},
        {"original": "4111 1111 1111 1111", "placeholder": "[CARD]"},
    ]


# Checks that a payment card number is replaced when a CVV follows it.
def test_card_number_is_replaced_when_a_cvv_follows() -> None:
    result = anonymise("Card 4111111111111111 123 on file.")

    assert result["type"] == "anonymised"
    assert result["text"] == "Card [CARD] 123 on file."
    assert result["replacements"] == [
        {"original": "4111111111111111", "placeholder": "[CARD]"},
    ]


# Checks that a value with the wrong Luhn check digit stays in the paste.
def test_wrong_luhn_digit_stays_in_the_paste() -> None:
    result = anonymise("Card 4111111111111112 on file.")

    assert result["type"] == "anonymised"
    assert result["text"] == "Card 4111111111111112 on file."
    assert result["replacements"] == []


# Checks that a +44 phone number stays [PHONE] when its digits also pass the Luhn check.
def test_plus44_phone_with_luhn_digits_stays_a_phone() -> None:
    result = anonymise("Call +44 7700 900007 today.")

    assert result["type"] == "anonymised"
    assert result["text"] == "Call [PHONE] today."
    assert result["replacements"] == [
        {"original": "+44 7700 900007", "placeholder": "[PHONE]"},
    ]


# Checks that a longer card overlapping an NHS number is replaced once with [CARD].
def test_longer_card_overlapping_an_nhs_number_is_replaced_with_card() -> None:
    result = anonymise("NHS 9434765919 05")

    assert result["type"] == "anonymised"
    assert result["text"] == "NHS [CARD]"
    assert result["replacements"] == [
        {"original": "9434765919 05", "placeholder": "[CARD]"},
    ]


# Checks that a URL stays [URL] when it contains a payment card number.
def test_url_with_a_payment_card_number_stays_a_url() -> None:
    result = anonymise("See https://example.com/pay/4111111111111111 today.")

    assert result["type"] == "anonymised"
    assert result["text"] == "See [URL] today."
    assert result["replacements"] == [
        {
            "original": "https://example.com/pay/4111111111111111",
            "placeholder": "[URL]",
        },
    ]


# Checks that email replacement from the earlier slice still works.
def test_email_replacement_still_works() -> None:
    result = anonymise("Write to ben@example.com today.")

    assert result["type"] == "anonymised"
    assert result["text"] == "Write to [EMAIL] today."
    assert result["replacements"] == [
        {"original": "ben@example.com", "placeholder": "[EMAIL]"},
    ]


# Checks that postcode replacement from the earlier slice still works.
def test_postcode_replacement_still_works() -> None:
    result = anonymise("Patient lives at SW1A 1AA.")

    assert result["type"] == "anonymised"
    assert result["text"] == "Patient lives at [POSTCODE]."
    assert result["replacements"] == [
        {"original": "SW1A 1AA", "placeholder": "[POSTCODE]"},
    ]


# Checks that phone replacement from the earlier slice still works.
def test_phone_replacement_still_works() -> None:
    result = anonymise("Call 07700 900123 today.")

    assert result["type"] == "anonymised"
    assert result["text"] == "Call [PHONE] today."
    assert result["replacements"] == [
        {"original": "07700 900123", "placeholder": "[PHONE]"},
    ]


# Checks that National Insurance number replacement from the earlier slice still works.
def test_ni_number_replacement_still_works() -> None:
    result = anonymise("NI number QQ123456C on file.")

    assert result["type"] == "anonymised"
    assert result["text"] == "NI number [NI_NUMBER] on file."
    assert result["replacements"] == [
        {"original": "QQ123456C", "placeholder": "[NI_NUMBER]"},
    ]


# Checks that NHS number replacement from the earlier slice still works.
def test_nhs_number_replacement_still_works() -> None:
    result = anonymise("NHS number 9434765919 on file.")

    assert result["type"] == "anonymised"
    assert result["text"] == "NHS number [NHS_NUMBER] on file."
    assert result["replacements"] == [
        {"original": "9434765919", "placeholder": "[NHS_NUMBER]"},
    ]


# Checks that URL replacement from the earlier slice still works.
def test_url_replacement_still_works() -> None:
    result = anonymise("See https://example.com/notes today.")

    assert result["type"] == "anonymised"
    assert result["text"] == "See [URL] today."
    assert result["replacements"] == [
        {"original": "https://example.com/notes", "placeholder": "[URL]"},
    ]


# Checks that IP replacement from the earlier slice still works.
def test_ip_replacement_still_works() -> None:
    result = anonymise("Server is at 192.0.2.1 today.")

    assert result["type"] == "anonymised"
    assert result["text"] == "Server is at [IP] today."
    assert result["replacements"] == [
        {"original": "192.0.2.1", "placeholder": "[IP]"},
    ]


# Checks that a paste with earlier identifiers and a card replaces each with its own placeholder.
def test_earlier_identifiers_and_card_are_all_replaced() -> None:
    result = anonymise(
        "Write to ben@example.com at SW1A 1AA, call 07700 900123, NI QQ123456C, NHS 9434765919, see https://example.com/notes, server 192.0.2.1, card 4111111111111111."
    )

    assert result["text"] == (
        "Write to [EMAIL] at [POSTCODE], call [PHONE], NI [NI_NUMBER], NHS [NHS_NUMBER], see [URL], server [IP], card [CARD]."
    )
    assert result["replacements"] == [
        {"original": "ben@example.com", "placeholder": "[EMAIL]"},
        {"original": "SW1A 1AA", "placeholder": "[POSTCODE]"},
        {"original": "07700 900123", "placeholder": "[PHONE]"},
        {"original": "QQ123456C", "placeholder": "[NI_NUMBER]"},
        {"original": "9434765919", "placeholder": "[NHS_NUMBER]"},
        {"original": "https://example.com/notes", "placeholder": "[URL]"},
        {"original": "192.0.2.1", "placeholder": "[IP]"},
        {"original": "4111111111111111", "placeholder": "[CARD]"},
    ]
