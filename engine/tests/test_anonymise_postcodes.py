from anonymise_it.anonymise import anonymise


# Checks that a UK postcode in the paste is replaced with [POSTCODE].
def test_postcode_is_replaced_with_postcode_placeholder() -> None:
    result = anonymise("Patient lives at SW1A 1AA.")

    assert result["type"] == "anonymised"
    assert result["text"] == "Patient lives at [POSTCODE]."


# Checks that anonymise returns the replacement list for the cleaned paste.
def test_anonymise_returns_the_postcode_replacement_list() -> None:
    result = anonymise("Patient lives at SW1A 1AA.")

    assert result["replacements"] == [
        {"original": "SW1A 1AA", "placeholder": "[POSTCODE]"},
    ]


# Checks that the same original postcode gets the same placeholder within one paste.
def test_same_postcode_gets_the_same_placeholder() -> None:
    result = anonymise("Clinic at SW1A 1AA, then clinic at SW1A 1AA again.")

    assert result["text"] == "Clinic at [POSTCODE], then clinic at [POSTCODE] again."
    assert result["replacements"] == [
        {"original": "SW1A 1AA", "placeholder": "[POSTCODE]"},
        {"original": "SW1A 1AA", "placeholder": "[POSTCODE]"},
    ]


# Checks that email replacement from the earlier slice still works.
def test_email_replacement_still_works() -> None:
    result = anonymise("Write to ben@example.com today.")

    assert result["type"] == "anonymised"
    assert result["text"] == "Write to [EMAIL] today."
    assert result["replacements"] == [
        {"original": "ben@example.com", "placeholder": "[EMAIL]"},
    ]


# Checks that an email stays [EMAIL] when part of it also looks like a UK postcode.
def test_email_with_postcode_shaped_text_stays_an_email() -> None:
    result = anonymise("Write to m11aa@example.com today.")

    assert result["type"] == "anonymised"
    assert result["text"] == "Write to [EMAIL] today."
    assert result["replacements"] == [
        {"original": "m11aa@example.com", "placeholder": "[EMAIL]"},
    ]


# Checks that a paste with both an email and a postcode replaces each with its own placeholder.
def test_email_and_postcode_are_both_replaced() -> None:
    result = anonymise("Write to ben@example.com at SW1A 1AA.")

    assert result["text"] == "Write to [EMAIL] at [POSTCODE]."
    assert result["replacements"] == [
        {"original": "ben@example.com", "placeholder": "[EMAIL]"},
        {"original": "SW1A 1AA", "placeholder": "[POSTCODE]"},
    ]


# Checks that matching is exact and case-sensitive, so differently cased postcodes stay separate originals.
def test_postcode_matching_is_exact_and_case_sensitive() -> None:
    result = anonymise("Clinic at SW1A 1AA and sw1a 1aa.")

    assert result["text"] == "Clinic at [POSTCODE] and [POSTCODE]."
    assert result["replacements"] == [
        {"original": "SW1A 1AA", "placeholder": "[POSTCODE]"},
        {"original": "sw1a 1aa", "placeholder": "[POSTCODE]"},
    ]
