from anonymise_it.detect import detect


# Checks that the detector returns an email span for an address in the paste.
def test_detector_finds_an_email_span() -> None:
    spans = detect("Write to ben@example.com today.")

    assert spans == [
        {
            "start": 9,
            "end": 24,
            "label": "EMAIL",
            "text": "ben@example.com",
        }
    ]


# Checks that the detector returns a postcode span for a UK postcode in the paste.
def test_detector_finds_a_uk_postcode_span() -> None:
    spans = detect("Patient lives at SW1A 1AA.")

    assert spans == [
        {
            "start": 17,
            "end": 25,
            "label": "POSTCODE",
            "text": "SW1A 1AA",
        }
    ]


# Checks that the detector finds the other standard UK postcode formats.
def test_detector_finds_standard_uk_postcode_formats() -> None:
    examples = [
        ("M1 1AA", 0, 6),
        ("M60 1NW", 0, 7),
        ("CR2 6XH", 0, 7),
        ("DN55 1PT", 0, 8),
        ("W1A 0AX", 0, 7),
        ("EC1A 1BB", 0, 8),
        ("GIR 0AA", 0, 7),
    ]

    for postcode, start, end in examples:
        spans = detect(postcode)
        assert spans == [
            {
                "start": start,
                "end": end,
                "label": "POSTCODE",
                "text": postcode,
            }
        ]


# Checks that the detector finds a UK postcode written in lowercase or without a space.
def test_detector_finds_lowercase_and_unspaced_postcodes() -> None:
    lowercase_spans = detect("Patient lives at sw1a 1aa.")
    unspaced_spans = detect("Patient lives at SW1A1AA.")

    assert lowercase_spans == [
        {
            "start": 17,
            "end": 25,
            "label": "POSTCODE",
            "text": "sw1a 1aa",
        }
    ]
    assert unspaced_spans == [
        {
            "start": 17,
            "end": 24,
            "label": "POSTCODE",
            "text": "SW1A1AA",
        }
    ]


# Checks that the detector returns a phone span for a UK phone number in the paste.
def test_detector_finds_a_uk_phone_span() -> None:
    spans = detect("Call 07700 900123 today.")

    assert spans == [
        {
            "start": 5,
            "end": 17,
            "label": "PHONE",
            "text": "07700 900123",
        }
    ]


# Checks that the detector finds a hyphenated UK phone number.
def test_detector_finds_a_hyphenated_uk_phone_number() -> None:
    spans = detect("Call 07700-900123 today.")

    assert spans == [
        {
            "start": 5,
            "end": 17,
            "label": "PHONE",
            "text": "07700-900123",
        }
    ]


# Checks that the detector finds a UK phone number wrapped in brackets.
def test_detector_finds_a_uk_phone_number_wrapped_in_brackets() -> None:
    spans = detect("Call (07700 900123) today.")

    assert spans == [
        {
            "start": 5,
            "end": 19,
            "label": "PHONE",
            "text": "(07700 900123)",
        }
    ]


# Checks that the detector finds a UK phone number with a bracketed area code.
def test_detector_finds_a_bracketed_uk_phone_number() -> None:
    spans = detect("Call (020) 7946 0958 today.")

    assert spans == [
        {
            "start": 5,
            "end": 20,
            "label": "PHONE",
            "text": "(020) 7946 0958",
        }
    ]


# Checks that the detector keeps +44 with the rest of a UK number that still has the trunk 0.
def test_detector_finds_plus44_uk_phone_with_trunk_zero() -> None:
    spans = detect("Call +44 07700 900123 today.")

    assert spans == [
        {
            "start": 5,
            "end": 21,
            "label": "PHONE",
            "text": "+44 07700 900123",
        }
    ]


# Checks that the detector finds a +44 UK phone number that keeps (0) after the country code.
def test_detector_finds_plus44_uk_phone_with_bracketed_trunk_zero() -> None:
    spans = detect("Call +44 (0)7700 900123 today.")

    assert spans == [
        {
            "start": 5,
            "end": 23,
            "label": "PHONE",
            "text": "+44 (0)7700 900123",
        }
    ]


# Checks that the detector finds a UK phone number written with (+44).
def test_detector_finds_bracketed_plus44_uk_phone_number() -> None:
    spans = detect("Call (+44) 7700 900123 today.")

    assert spans == [
        {
            "start": 5,
            "end": 22,
            "label": "PHONE",
            "text": "(+44) 7700 900123",
        }
    ]


# Checks that the detector finds a UK phone number written with 00-44.
def test_detector_finds_00_hyphen_44_uk_phone_number() -> None:
    spans = detect("Call 00-44-7700-900123 today.")

    assert spans == [
        {
            "start": 5,
            "end": 22,
            "label": "PHONE",
            "text": "00-44-7700-900123",
        }
    ]


# Checks that the detector finds a UK phone number written with 00 44.
def test_detector_finds_00_44_uk_phone_number() -> None:
    spans = detect("Call 00 44 7700 900123 today.")

    assert spans == [
        {
            "start": 5,
            "end": 22,
            "label": "PHONE",
            "text": "00 44 7700 900123",
        }
    ]


# Checks that the detector finds a UK phone number written with the 0044 prefix.
def test_detector_finds_0044_uk_phone_number() -> None:
    spans = detect("Call 0044 7700 900123 today.")

    assert spans == [
        {
            "start": 5,
            "end": 21,
            "label": "PHONE",
            "text": "0044 7700 900123",
        }
    ]


# Checks that the detector finds other common UK phone-number formats.
def test_detector_finds_common_uk_phone_formats() -> None:
    examples = [
        ("07700900123", 0, 11),
        ("020 7946 0958", 0, 13),
        ("+44 7700 900123", 0, 15),
        ("+447700900123", 0, 13),
    ]

    for phone, start, end in examples:
        spans = detect(phone)
        assert spans == [
            {
                "start": start,
                "end": end,
                "label": "PHONE",
                "text": phone,
            }
        ]


# Checks that an email stays an email when part of it also looks like a UK phone number.
def test_detector_keeps_email_when_it_contains_phone_shaped_text() -> None:
    spans = detect("Write to call07700900123@example.com today.")

    assert spans == [
        {
            "start": 9,
            "end": 36,
            "label": "EMAIL",
            "text": "call07700900123@example.com",
        }
    ]


# Checks that a closing parenthesis after a phone number stays outside the span.
def test_detector_leaves_a_sentence_parenthesis_after_a_uk_phone_number() -> None:
    spans = detect("Please call (office 020 7946 0958) tomorrow.")

    assert spans == [
        {
            "start": 20,
            "end": 33,
            "label": "PHONE",
            "text": "020 7946 0958",
        }
    ]


# Checks that a closing parenthesis after a mobile number stays outside the span.
def test_detector_leaves_a_sentence_parenthesis_after_a_uk_mobile_number() -> None:
    spans = detect("See note (mobile 07700 900123).")

    assert spans == [
        {
            "start": 17,
            "end": 29,
            "label": "PHONE",
            "text": "07700 900123",
        }
    ]


# Checks that an opening parenthesis before a phone number stays outside the span.
def test_detector_leaves_an_unmatched_opening_parenthesis_before_a_uk_phone_number() -> None:
    spans = detect("Call (07700 900123 today.")

    assert spans == [
        {
            "start": 6,
            "end": 18,
            "label": "PHONE",
            "text": "07700 900123",
        }
    ]


# Checks that an unmatched closing parenthesis after a phone number stays outside the span.
def test_detector_leaves_an_unmatched_closing_parenthesis_after_a_uk_phone_number() -> None:
    spans = detect("Call 07700 900123) today.")

    assert spans == [
        {
            "start": 5,
            "end": 17,
            "label": "PHONE",
            "text": "07700 900123",
        }
    ]


# Checks that an extra closing parenthesis after a bracketed area code stays outside the span.
def test_detector_leaves_an_extra_parenthesis_after_a_bracketed_area_code() -> None:
    spans = detect("Call (020) 7946 0958) today.")

    assert spans == [
        {
            "start": 5,
            "end": 20,
            "label": "PHONE",
            "text": "(020) 7946 0958",
        }
    ]


# Checks that the detector keeps both brackets when +44 is followed by a wrapped national number.
def test_detector_finds_plus44_then_a_wrapped_uk_national_number() -> None:
    spans = detect("Call +44 (07700 900123) today.")

    assert spans == [
        {
            "start": 5,
            "end": 23,
            "label": "PHONE",
            "text": "+44 (07700 900123)",
        }
    ]


# Checks that the detector keeps both brackets when +44 is followed by a wrapped number without the trunk 0.
def test_detector_finds_plus44_then_a_wrapped_uk_number_without_trunk_zero() -> None:
    spans = detect("Call +44 (7700 900123) today.")

    assert spans == [
        {
            "start": 5,
            "end": 22,
            "label": "PHONE",
            "text": "+44 (7700 900123)",
        }
    ]


# Checks that the detector keeps both brackets when 0044 is followed by a wrapped national number.
def test_detector_finds_0044_then_a_wrapped_uk_national_number() -> None:
    spans = detect("Call 0044 (07700 900123) today.")

    assert spans == [
        {
            "start": 5,
            "end": 24,
            "label": "PHONE",
            "text": "0044 (07700 900123)",
        }
    ]


# Checks that the detector keeps both wraps when (+44) is followed by a wrapped national number.
def test_detector_finds_bracketed_plus44_then_a_wrapped_uk_national_number() -> None:
    spans = detect("Call (+44) (07700 900123) today.")

    assert spans == [
        {
            "start": 5,
            "end": 25,
            "label": "PHONE",
            "text": "(+44) (07700 900123)",
        }
    ]


# Checks that the detector keeps both brackets when +44 is followed by a wrapped landline number.
def test_detector_finds_plus44_then_a_wrapped_uk_landline_number() -> None:
    spans = detect("Call +44 (020 7946 0958) today.")

    assert spans == [
        {
            "start": 5,
            "end": 24,
            "label": "PHONE",
            "text": "+44 (020 7946 0958)",
        }
    ]


# Checks that an email stays an email when part of it looks like a hyphenated UK phone number.
def test_detector_keeps_email_when_it_contains_hyphenated_phone_shaped_text() -> None:
    spans = detect("Write to call07700-900123@example.com today.")

    assert spans == [
        {
            "start": 9,
            "end": 37,
            "label": "EMAIL",
            "text": "call07700-900123@example.com",
        }
    ]


# Checks that the detector returns a National Insurance number span in the paste.
def test_detector_finds_a_national_insurance_number_span() -> None:
    spans = detect("NI number QQ123456C on file.")

    assert spans == [
        {
            "start": 10,
            "end": 19,
            "label": "NI_NUMBER",
            "text": "QQ123456C",
        }
    ]


# Checks that the detector finds a National Insurance number in the official spaced form.
def test_detector_finds_a_spaced_national_insurance_number() -> None:
    spans = detect("NI number QQ 12 34 56 C on file.")

    assert spans == [
        {
            "start": 10,
            "end": 23,
            "label": "NI_NUMBER",
            "text": "QQ 12 34 56 C",
        }
    ]


# Checks that the detector finds a National Insurance number written in lowercase.
def test_detector_finds_a_lowercase_national_insurance_number() -> None:
    spans = detect("NI number qq123456c on file.")

    assert spans == [
        {
            "start": 10,
            "end": 19,
            "label": "NI_NUMBER",
            "text": "qq123456c",
        }
    ]


# Checks that the detector finds a hyphenated National Insurance number.
def test_detector_finds_a_hyphenated_national_insurance_number() -> None:
    spans = detect("NI number QQ-12-34-56-C on file.")

    assert spans == [
        {
            "start": 10,
            "end": 23,
            "label": "NI_NUMBER",
            "text": "QQ-12-34-56-C",
        }
    ]


# Checks that an email stays an email when part of it looks like a National Insurance number.
def test_detector_keeps_email_when_it_contains_ni_number_shaped_text() -> None:
    spans = detect("Write to qq123456c@example.com today.")

    assert spans == [
        {
            "start": 9,
            "end": 30,
            "label": "EMAIL",
            "text": "qq123456c@example.com",
        }
    ]


# Checks that a value ending outside A to D is left unmatched, because a National Insurance number ends in A, B, C, or D.
def test_detector_leaves_a_suffix_outside_a_to_d() -> None:
    spans = detect("NI number QQ123456E on file.")

    assert spans == []


# Checks that the detector returns an NHS number span in the paste.
def test_detector_finds_an_nhs_number_span() -> None:
    spans = detect("NHS number 9434765919 on file.")

    assert spans == [
        {
            "start": 11,
            "end": 21,
            "label": "NHS_NUMBER",
            "text": "9434765919",
        }
    ]


# Checks that the detector finds an NHS number in the official spaced 3-3-4 form.
def test_detector_finds_a_spaced_nhs_number() -> None:
    spans = detect("NHS number 943 476 5919 on file.")

    assert spans == [
        {
            "start": 11,
            "end": 23,
            "label": "NHS_NUMBER",
            "text": "943 476 5919",
        }
    ]


# Checks that the detector finds a hyphenated NHS number.
def test_detector_finds_a_hyphenated_nhs_number() -> None:
    spans = detect("NHS number 943-476-5919 on file.")

    assert spans == [
        {
            "start": 11,
            "end": 23,
            "label": "NHS_NUMBER",
            "text": "943-476-5919",
        }
    ]


# Checks that an email stays an email when part of it looks like an NHS number.
def test_detector_keeps_email_when_it_contains_nhs_number_shaped_text() -> None:
    spans = detect("Write to 9434765919@example.com today.")

    assert spans == [
        {
            "start": 9,
            "end": 31,
            "label": "EMAIL",
            "text": "9434765919@example.com",
        }
    ]


# Checks that a valid NHS number is labelled NHS_NUMBER even when it also looks like a UK phone number.
def test_detector_labels_a_valid_nhs_number_that_also_looks_like_a_phone() -> None:
    spans = detect("NHS number 0123456789 on file.")

    assert spans == [
        {
            "start": 11,
            "end": 21,
            "label": "NHS_NUMBER",
            "text": "0123456789",
        }
    ]


# Checks that a 10-digit UK phone number that fails the NHS check digit stays a phone span.
def test_detector_keeps_a_ten_digit_phone_that_fails_the_nhs_check_digit() -> None:
    spans = detect("Call 0770090012 today.")

    assert spans == [
        {
            "start": 5,
            "end": 15,
            "label": "PHONE",
            "text": "0770090012",
        }
    ]


# Checks that a 10-digit value with the wrong check digit is left unmatched.
def test_detector_leaves_an_nhs_number_with_the_wrong_check_digit() -> None:
    spans = detect("NHS number 9434765918 on file.")

    assert spans == []


# Checks that the detector finds an NHS number whose check digit is 0.
def test_detector_finds_an_nhs_number_with_check_digit_zero() -> None:
    spans = detect("NHS number 1000000060 on file.")

    assert spans == [
        {
            "start": 11,
            "end": 21,
            "label": "NHS_NUMBER",
            "text": "1000000060",
        }
    ]


# Checks that a 10-digit value is left unmatched when the check-digit calculation gives 10.
def test_detector_leaves_an_nhs_number_when_the_check_digit_would_be_ten() -> None:
    spans = detect("NHS number 1000000010 on file.")

    assert spans == []
