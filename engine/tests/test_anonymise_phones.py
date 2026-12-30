from anonymise_it.anonymise import anonymise


# Checks that a UK phone number in the paste is replaced with [PHONE].
def test_phone_is_replaced_with_phone_placeholder() -> None:
    result = anonymise("Call 07700 900123 today.")

    assert result["type"] == "anonymised"
    assert result["text"] == "Call [PHONE] today."


# Checks that anonymise returns the replacement list for the cleaned paste.
def test_anonymise_returns_the_phone_replacement_list() -> None:
    result = anonymise("Call 07700 900123 today.")

    assert result["replacements"] == [
        {"original": "07700 900123", "placeholder": "[PHONE]"},
    ]


# Checks that the same original phone number gets the same placeholder within one paste.
def test_same_phone_gets_the_same_placeholder() -> None:
    result = anonymise("Call 07700 900123, then call 07700 900123 again.")

    assert result["text"] == "Call [PHONE], then call [PHONE] again."
    assert result["replacements"] == [
        {"original": "07700 900123", "placeholder": "[PHONE]"},
        {"original": "07700 900123", "placeholder": "[PHONE]"},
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


# Checks that a paste with an email, a postcode, and a phone replaces each with its own placeholder.
def test_email_postcode_and_phone_are_all_replaced() -> None:
    result = anonymise("Write to ben@example.com at SW1A 1AA or call 07700 900123.")

    assert result["text"] == "Write to [EMAIL] at [POSTCODE] or call [PHONE]."
    assert result["replacements"] == [
        {"original": "ben@example.com", "placeholder": "[EMAIL]"},
        {"original": "SW1A 1AA", "placeholder": "[POSTCODE]"},
        {"original": "07700 900123", "placeholder": "[PHONE]"},
    ]


# Checks that an email stays [EMAIL] when part of it also looks like a UK phone number.
def test_email_with_phone_shaped_text_stays_an_email() -> None:
    result = anonymise("Write to call07700900123@example.com today.")

    assert result["type"] == "anonymised"
    assert result["text"] == "Write to [EMAIL] today."
    assert result["replacements"] == [
        {"original": "call07700900123@example.com", "placeholder": "[EMAIL]"},
    ]


# Checks that an email stays [EMAIL] when part of it looks like a hyphenated UK phone number.
def test_email_with_hyphenated_phone_shaped_text_stays_an_email() -> None:
    result = anonymise("Write to call07700-900123@example.com today.")

    assert result["type"] == "anonymised"
    assert result["text"] == "Write to [EMAIL] today."
    assert result["replacements"] == [
        {"original": "call07700-900123@example.com", "placeholder": "[EMAIL]"},
    ]


# Checks that a UK phone number wrapped in brackets is replaced with [PHONE].
def test_bracket_wrapped_phone_is_replaced_with_phone_placeholder() -> None:
    result = anonymise("Call (07700 900123) today.")

    assert result["type"] == "anonymised"
    assert result["text"] == "Call [PHONE] today."
    assert result["replacements"] == [
        {"original": "(07700 900123)", "placeholder": "[PHONE]"},
    ]


# Checks that a (+44) UK phone number is replaced with [PHONE].
def test_bracketed_plus44_phone_is_replaced_with_phone_placeholder() -> None:
    result = anonymise("Call (+44) 7700 900123 today.")

    assert result["type"] == "anonymised"
    assert result["text"] == "Call [PHONE] today."
    assert result["replacements"] == [
        {"original": "(+44) 7700 900123", "placeholder": "[PHONE]"},
    ]


# Checks that a hyphenated UK phone number is replaced with [PHONE].
def test_hyphenated_phone_is_replaced_with_phone_placeholder() -> None:
    result = anonymise("Call 07700-900123 today.")

    assert result["type"] == "anonymised"
    assert result["text"] == "Call [PHONE] today."
    assert result["replacements"] == [
        {"original": "07700-900123", "placeholder": "[PHONE]"},
    ]


# Checks that a 00-44 UK phone number is replaced with [PHONE].
def test_00_hyphen_44_phone_is_replaced_with_phone_placeholder() -> None:
    result = anonymise("Call 00-44-7700-900123 today.")

    assert result["type"] == "anonymised"
    assert result["text"] == "Call [PHONE] today."
    assert result["replacements"] == [
        {"original": "00-44-7700-900123", "placeholder": "[PHONE]"},
    ]


# Checks that a 00 44 UK phone number is replaced with [PHONE].
def test_00_44_phone_is_replaced_with_phone_placeholder() -> None:
    result = anonymise("Call 00 44 7700 900123 today.")

    assert result["type"] == "anonymised"
    assert result["text"] == "Call [PHONE] today."
    assert result["replacements"] == [
        {"original": "00 44 7700 900123", "placeholder": "[PHONE]"},
    ]


# Checks that other written UK phone-number forms are replaced with [PHONE].
def test_other_uk_phone_writings_are_replaced_with_phone_placeholder() -> None:
    examples = [
        "(020) 7946 0958",
        "+44 07700 900123",
        "+44 (0)7700 900123",
        "0044 7700 900123",
    ]

    for phone in examples:
        result = anonymise(f"Call {phone} today.")
        assert result["text"] == "Call [PHONE] today."
        assert result["replacements"] == [
            {"original": phone, "placeholder": "[PHONE]"},
        ]


# Checks that a sentence parenthesis after a phone number stays in the cleaned paste.
def test_sentence_parenthesis_after_phone_stays_in_the_paste() -> None:
    result = anonymise("Please call (office 020 7946 0958) tomorrow.")

    assert result["type"] == "anonymised"
    assert result["text"] == "Please call (office [PHONE]) tomorrow."
    assert result["replacements"] == [
        {"original": "020 7946 0958", "placeholder": "[PHONE]"},
    ]


# Checks that a sentence parenthesis after a mobile number stays in the cleaned paste.
def test_sentence_parenthesis_after_mobile_stays_in_the_paste() -> None:
    result = anonymise("See note (mobile 07700 900123).")

    assert result["type"] == "anonymised"
    assert result["text"] == "See note (mobile [PHONE])."
    assert result["replacements"] == [
        {"original": "07700 900123", "placeholder": "[PHONE]"},
    ]


# Checks that +44 followed by a wrapped national number is replaced with [PHONE].
def test_plus44_then_wrapped_national_phone_is_replaced_with_phone_placeholder() -> None:
    result = anonymise("Call +44 (07700 900123) today.")

    assert result["type"] == "anonymised"
    assert result["text"] == "Call [PHONE] today."
    assert result["replacements"] == [
        {"original": "+44 (07700 900123)", "placeholder": "[PHONE]"},
    ]


# Checks that other country-code wraps are replaced with [PHONE].
def test_country_code_wrapped_phones_are_replaced_with_phone_placeholder() -> None:
    examples = [
        "+44 (7700 900123)",
        "+44 (020 7946 0958)",
        "0044 (07700 900123)",
        "(+44) (07700 900123)",
    ]

    for phone in examples:
        result = anonymise(f"Call {phone} today.")
        assert result["text"] == "Call [PHONE] today."
        assert result["replacements"] == [
            {"original": phone, "placeholder": "[PHONE]"},
        ]


# Checks that matching is exact, so differently spaced phone numbers stay separate originals.
def test_phone_matching_is_exact() -> None:
    result = anonymise("Call 07700 900123 and 07700900123.")

    assert result["text"] == "Call [PHONE] and [PHONE]."
    assert result["replacements"] == [
        {"original": "07700 900123", "placeholder": "[PHONE]"},
        {"original": "07700900123", "placeholder": "[PHONE]"},
    ]
