from anonymise_it.anonymise import anonymise


# Checks that an overlapping phone and NHS stretch is replaced once with the longer span's placeholder.
def test_overlapping_phone_and_nhs_stretch_is_replaced_once() -> None:
    result = anonymise("Call 07700 943 476 5919 today.")

    assert result["type"] == "anonymised"
    assert result["text"] == "Call [PHONE] today."
    assert result["replacements"] == [
        {
            "original": "07700 943 476 5919",
            "placeholder": "[PHONE]",
        },
    ]


# Checks that an overlapping IP and card stretch is replaced once with [CARD].
def test_overlapping_ip_and_card_stretch_is_replaced_with_card() -> None:
    result = anonymise("192.0.2.0 4111111111111111")

    assert result["type"] == "anonymised"
    assert result["text"] == "[CARD]"
    assert result["replacements"] == [
        {
            "original": "192.0.2.0 4111111111111111",
            "placeholder": "[CARD]",
        },
    ]


# Checks that the second overlapping IP and card paste uses the combined stretch as the original.
def test_second_overlapping_ip_and_card_uses_the_combined_original() -> None:
    result = anonymise("192.0.2.10 4111111111111111")

    assert result["type"] == "anonymised"
    assert result["text"] == "[CARD]11111"
    assert result["replacements"] == [
        {
            "original": "192.0.2.10 41111111111",
            "placeholder": "[CARD]",
        },
    ]


# Checks that three overlapping UK-rule spans are replaced once as one stretch.
def test_three_overlapping_spans_are_replaced_once() -> None:
    result = anonymise("192.0.2.0 07700 900123 9")

    assert result["type"] == "anonymised"
    assert result["text"] == "[CARD]"
    assert result["replacements"] == [
        {
            "original": "192.0.2.0 07700 900123 9",
            "placeholder": "[CARD]",
        },
    ]


# Checks that touching postcode and phone spans are replaced separately.
def test_touching_postcode_and_phone_are_replaced_separately() -> None:
    result = anonymise("SW1A 1AA(07700 900123)")

    assert result["type"] == "anonymised"
    assert result["text"] == "[POSTCODE][PHONE]"
    assert result["replacements"] == [
        {"original": "SW1A 1AA", "placeholder": "[POSTCODE]"},
        {"original": "(07700 900123)", "placeholder": "[PHONE]"},
    ]


# Checks that an NHS number stays [NHS_NUMBER] when a phone covers the same digits.
def test_same_length_nhs_number_beats_a_phone() -> None:
    result = anonymise("NHS number 0123456789 on file.")

    assert result["type"] == "anonymised"
    assert result["text"] == "NHS number [NHS_NUMBER] on file."
    assert result["replacements"] == [
        {"original": "0123456789", "placeholder": "[NHS_NUMBER]"},
    ]


# Checks that an email stays [EMAIL] when a URL covers the same characters.
def test_same_length_email_beats_a_url() -> None:
    result = anonymise("www.a@b.co")

    assert result["type"] == "anonymised"
    assert result["text"] == "[EMAIL]"
    assert result["replacements"] == [
        {"original": "www.a@b.co", "placeholder": "[EMAIL]"},
    ]


# Checks that an overlapping postcode and email become one [EMAIL] stretch.
def test_overlapping_postcode_and_email_are_replaced_with_email() -> None:
    result = anonymise("m1 1aa@example.com")

    assert result["type"] == "anonymised"
    assert result["text"] == "[EMAIL]"
    assert result["replacements"] == [
        {"original": "m1 1aa@example.com", "placeholder": "[EMAIL]"},
    ]
