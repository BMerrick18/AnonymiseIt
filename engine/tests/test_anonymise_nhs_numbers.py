from anonymise_it.anonymise import anonymise


# Checks that an NHS number in the paste is replaced with [NHS_NUMBER].
def test_nhs_number_is_replaced_with_nhs_number_placeholder() -> None:
    result = anonymise("NHS number 9434765919 on file.")

    assert result["type"] == "anonymised"
    assert result["text"] == "NHS number [NHS_NUMBER] on file."


# Checks that anonymise returns the replacement list for the cleaned paste.
def test_anonymise_returns_the_nhs_number_replacement_list() -> None:
    result = anonymise("NHS number 9434765919 on file.")

    assert result["replacements"] == [
        {"original": "9434765919", "placeholder": "[NHS_NUMBER]"},
    ]


# Checks that the same original NHS number gets the same placeholder within one paste.
def test_same_nhs_number_gets_the_same_placeholder() -> None:
    result = anonymise("NHS 9434765919, then NHS 9434765919 again.")

    assert result["text"] == "NHS [NHS_NUMBER], then NHS [NHS_NUMBER] again."
    assert result["replacements"] == [
        {"original": "9434765919", "placeholder": "[NHS_NUMBER]"},
        {"original": "9434765919", "placeholder": "[NHS_NUMBER]"},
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


# Checks that a paste with earlier identifiers and an NHS number replaces each with its own placeholder.
def test_email_postcode_phone_ni_number_and_nhs_number_are_all_replaced() -> None:
    result = anonymise(
        "Write to ben@example.com at SW1A 1AA, call 07700 900123, NI QQ123456C, NHS 9434765919."
    )

    assert result["text"] == (
        "Write to [EMAIL] at [POSTCODE], call [PHONE], NI [NI_NUMBER], NHS [NHS_NUMBER]."
    )
    assert result["replacements"] == [
        {"original": "ben@example.com", "placeholder": "[EMAIL]"},
        {"original": "SW1A 1AA", "placeholder": "[POSTCODE]"},
        {"original": "07700 900123", "placeholder": "[PHONE]"},
        {"original": "QQ123456C", "placeholder": "[NI_NUMBER]"},
        {"original": "9434765919", "placeholder": "[NHS_NUMBER]"},
    ]


# Checks that an email stays [EMAIL] when part of it looks like an NHS number.
def test_email_with_nhs_number_shaped_text_stays_an_email() -> None:
    result = anonymise("Write to 9434765919@example.com today.")

    assert result["type"] == "anonymised"
    assert result["text"] == "Write to [EMAIL] today."
    assert result["replacements"] == [
        {"original": "9434765919@example.com", "placeholder": "[EMAIL]"},
    ]


# Checks that a valid NHS number that also looks like a phone is replaced once with [NHS_NUMBER].
def test_valid_nhs_number_that_looks_like_a_phone_is_replaced_once() -> None:
    result = anonymise("NHS number 0123456789 on file.")

    assert result["type"] == "anonymised"
    assert result["text"] == "NHS number [NHS_NUMBER] on file."
    assert result["replacements"] == [
        {"original": "0123456789", "placeholder": "[NHS_NUMBER]"},
    ]


# Checks that a 10-digit UK phone number that fails the NHS check digit stays [PHONE].
def test_ten_digit_phone_that_fails_the_nhs_check_digit_stays_a_phone() -> None:
    result = anonymise("Call 0770090012 today.")

    assert result["type"] == "anonymised"
    assert result["text"] == "Call [PHONE] today."
    assert result["replacements"] == [
        {"original": "0770090012", "placeholder": "[PHONE]"},
    ]


# Checks that other written NHS number forms are replaced with [NHS_NUMBER].
def test_other_nhs_number_writings_are_replaced_with_nhs_number_placeholder() -> None:
    examples = [
        "943 476 5919",
        "943-476-5919",
    ]

    for nhs_number in examples:
        result = anonymise(f"NHS number {nhs_number} on file.")
        assert result["text"] == "NHS number [NHS_NUMBER] on file."
        assert result["replacements"] == [
            {"original": nhs_number, "placeholder": "[NHS_NUMBER]"},
        ]


# Checks that matching is exact, so differently written NHS numbers stay separate originals.
def test_nhs_number_matching_is_exact() -> None:
    result = anonymise("NHS 9434765919 and 943 476 5919.")

    assert result["text"] == "NHS [NHS_NUMBER] and [NHS_NUMBER]."
    assert result["replacements"] == [
        {"original": "9434765919", "placeholder": "[NHS_NUMBER]"},
        {"original": "943 476 5919", "placeholder": "[NHS_NUMBER]"},
    ]


# Checks that a 10-digit value with the wrong check digit stays in the paste.
def test_wrong_nhs_check_digit_stays_in_the_paste() -> None:
    result = anonymise("NHS number 9434765918 on file.")

    assert result["type"] == "anonymised"
    assert result["text"] == "NHS number 9434765918 on file."
    assert result["replacements"] == []
