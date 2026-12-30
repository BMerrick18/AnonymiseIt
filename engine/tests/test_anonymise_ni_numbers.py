from anonymise_it.anonymise import anonymise


# Checks that a National Insurance number in the paste is replaced with [NI_NUMBER].
def test_ni_number_is_replaced_with_ni_number_placeholder() -> None:
    result = anonymise("NI number QQ123456C on file.")

    assert result["type"] == "anonymised"
    assert result["text"] == "NI number [NI_NUMBER] on file."


# Checks that anonymise returns the replacement list for the cleaned paste.
def test_anonymise_returns_the_ni_number_replacement_list() -> None:
    result = anonymise("NI number QQ123456C on file.")

    assert result["replacements"] == [
        {"original": "QQ123456C", "placeholder": "[NI_NUMBER]"},
    ]


# Checks that the same original National Insurance number gets the same placeholder within one paste.
def test_same_ni_number_gets_the_same_placeholder() -> None:
    result = anonymise("NI QQ123456C, then NI QQ123456C again.")

    assert result["text"] == "NI [NI_NUMBER], then NI [NI_NUMBER] again."
    assert result["replacements"] == [
        {"original": "QQ123456C", "placeholder": "[NI_NUMBER]"},
        {"original": "QQ123456C", "placeholder": "[NI_NUMBER]"},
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


# Checks that a paste with earlier identifiers and an NI number replaces each with its own placeholder.
def test_email_postcode_phone_and_ni_number_are_all_replaced() -> None:
    result = anonymise(
        "Write to ben@example.com at SW1A 1AA, call 07700 900123, NI QQ123456C."
    )

    assert result["text"] == (
        "Write to [EMAIL] at [POSTCODE], call [PHONE], NI [NI_NUMBER]."
    )
    assert result["replacements"] == [
        {"original": "ben@example.com", "placeholder": "[EMAIL]"},
        {"original": "SW1A 1AA", "placeholder": "[POSTCODE]"},
        {"original": "07700 900123", "placeholder": "[PHONE]"},
        {"original": "QQ123456C", "placeholder": "[NI_NUMBER]"},
    ]


# Checks that an email stays [EMAIL] when part of it looks like a National Insurance number.
def test_email_with_ni_number_shaped_text_stays_an_email() -> None:
    result = anonymise("Write to qq123456c@example.com today.")

    assert result["type"] == "anonymised"
    assert result["text"] == "Write to [EMAIL] today."
    assert result["replacements"] == [
        {"original": "qq123456c@example.com", "placeholder": "[EMAIL]"},
    ]


# Checks that other written National Insurance number forms are replaced with [NI_NUMBER].
def test_other_ni_number_writings_are_replaced_with_ni_number_placeholder() -> None:
    examples = [
        "QQ 12 34 56 C",
        "QQ-12-34-56-C",
        "qq123456c",
    ]

    for ni_number in examples:
        result = anonymise(f"NI number {ni_number} on file.")
        assert result["text"] == "NI number [NI_NUMBER] on file."
        assert result["replacements"] == [
            {"original": ni_number, "placeholder": "[NI_NUMBER]"},
        ]


# Checks that matching is exact and case-sensitive, so differently cased NI numbers stay separate originals.
def test_ni_number_matching_is_exact_and_case_sensitive() -> None:
    result = anonymise("NI QQ123456C and qq123456c.")

    assert result["text"] == "NI [NI_NUMBER] and [NI_NUMBER]."
    assert result["replacements"] == [
        {"original": "QQ123456C", "placeholder": "[NI_NUMBER]"},
        {"original": "qq123456c", "placeholder": "[NI_NUMBER]"},
    ]


# Checks that a value ending outside A to D stays in the paste, because a National Insurance number ends in A, B, C, or D.
def test_suffix_outside_a_to_d_stays_in_the_paste() -> None:
    result = anonymise("NI number QQ123456E on file.")

    assert result["type"] == "anonymised"
    assert result["text"] == "NI number QQ123456E on file."
    assert result["replacements"] == []
