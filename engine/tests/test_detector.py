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


# Checks that the detector returns a URL span for an https address in the paste.
def test_detector_finds_an_https_url_span() -> None:
    spans = detect("See https://example.com/notes today.")

    assert spans == [
        {
            "start": 4,
            "end": 29,
            "label": "URL",
            "text": "https://example.com/notes",
        }
    ]


# Checks that the detector returns a URL span for a www address in the paste.
def test_detector_finds_a_www_url_span() -> None:
    spans = detect("See www.example.com/notes today.")

    assert spans == [
        {
            "start": 4,
            "end": 25,
            "label": "URL",
            "text": "www.example.com/notes",
        }
    ]


# Checks that the detector returns a URL span for an http address in the paste.
def test_detector_finds_an_http_url_span() -> None:
    spans = detect("See http://example.com/notes today.")

    assert spans == [
        {
            "start": 4,
            "end": 28,
            "label": "URL",
            "text": "http://example.com/notes",
        }
    ]


# Checks that an email stays an email when the domain could look like a URL.
def test_detector_keeps_email_when_it_contains_url_shaped_text() -> None:
    spans = detect("Write to ben@example.com today.")

    assert spans == [
        {
            "start": 9,
            "end": 24,
            "label": "EMAIL",
            "text": "ben@example.com",
        }
    ]


# Checks that a URL stays a URL when it contains a UK phone number.
def test_detector_keeps_url_when_it_contains_a_phone_number() -> None:
    spans = detect("See https://example.com/call/07700900123 today.")

    assert spans == [
        {
            "start": 4,
            "end": 40,
            "label": "URL",
            "text": "https://example.com/call/07700900123",
        }
    ]


# Checks that a URL stays a URL when it contains an email address.
def test_detector_keeps_url_when_it_contains_an_email() -> None:
    spans = detect("See https://example.com/contact/ben@example.com today.")

    assert spans == [
        {
            "start": 4,
            "end": 47,
            "label": "URL",
            "text": "https://example.com/contact/ben@example.com",
        }
    ]


# Checks that an email stays an email when the domain starts with www.
def test_detector_keeps_email_when_the_domain_starts_with_www() -> None:
    spans = detect("Write to ben@www.example.com today.")

    assert spans == [
        {
            "start": 9,
            "end": 28,
            "label": "EMAIL",
            "text": "ben@www.example.com",
        }
    ]


# Checks that sentence punctuation after a URL stays outside the span.
def test_detector_leaves_sentence_punctuation_after_a_url() -> None:
    spans = detect("See https://example.com/notes, then stop.")

    assert spans == [
        {
            "start": 4,
            "end": 29,
            "label": "URL",
            "text": "https://example.com/notes",
        }
    ]


# Checks that a closing parenthesis after a URL stays outside the span.
def test_detector_leaves_a_sentence_parenthesis_after_a_url() -> None:
    spans = detect("See the notes (https://example.com/notes).")

    assert spans == [
        {
            "start": 15,
            "end": 40,
            "label": "URL",
            "text": "https://example.com/notes",
        }
    ]


# Checks that wrapping angle brackets stay outside the URL span.
def test_detector_leaves_wrapping_angle_brackets_around_a_url() -> None:
    spans = detect("See <https://example.com/notes> today.")

    assert spans == [
        {
            "start": 5,
            "end": 30,
            "label": "URL",
            "text": "https://example.com/notes",
        }
    ]


# Checks that wrapping ASCII quotes stay outside the URL span.
def test_detector_leaves_wrapping_ascii_quotes_around_a_url() -> None:
    spans = detect('See "https://example.com/notes" today.')

    assert spans == [
        {
            "start": 5,
            "end": 30,
            "label": "URL",
            "text": "https://example.com/notes",
        }
    ]


# Checks that wrapping curly quotes stay outside the URL span.
def test_detector_leaves_wrapping_curly_quotes_around_a_url() -> None:
    spans = detect("See “https://example.com/notes” today.")

    assert spans == [
        {
            "start": 5,
            "end": 30,
            "label": "URL",
            "text": "https://example.com/notes",
        }
    ]


# Checks that a Wikipedia-style URL keeps a balanced closing parenthesis.
def test_detector_keeps_a_balanced_parenthesis_in_a_wikipedia_url() -> None:
    spans = detect(
        "See https://en.wikipedia.org/wiki/Python_(programming_language) today."
    )

    assert spans == [
        {
            "start": 4,
            "end": 63,
            "label": "URL",
            "text": "https://en.wikipedia.org/wiki/Python_(programming_language)",
        }
    ]


# Checks that an IPv6 URL keeps its balanced closing square bracket.
def test_detector_keeps_a_balanced_bracket_in_an_ipv6_url() -> None:
    spans = detect("See https://[::1] today.")

    assert spans == [
        {
            "start": 4,
            "end": 17,
            "label": "URL",
            "text": "https://[::1]",
        }
    ]


# Checks that wrapping square brackets stay outside the URL span.
def test_detector_leaves_wrapping_square_brackets_around_a_url() -> None:
    spans = detect("See [https://example.com/notes] today.")

    assert spans == [
        {
            "start": 5,
            "end": 30,
            "label": "URL",
            "text": "https://example.com/notes",
        }
    ]


# Checks that a quoted query value stays inside the URL span.
def test_detector_keeps_a_quoted_query_value_in_a_url() -> None:
    spans = detect('See https://example.com/?q="x" today.')

    assert spans == [
        {
            "start": 4,
            "end": 30,
            "label": "URL",
            "text": 'https://example.com/?q="x"',
        }
    ]


# Checks that mixed trailing marks stay outside the URL span.
def test_detector_leaves_mixed_trailing_marks_after_a_url() -> None:
    spans = detect("See https://example.com/notes>.")

    assert spans == [
        {
            "start": 4,
            "end": 29,
            "label": "URL",
            "text": "https://example.com/notes",
        }
    ]


# Checks that a wrapping quote and a trailing angle bracket both stay outside the URL span.
def test_detector_leaves_a_wrapping_quote_and_angle_bracket_after_a_url() -> None:
    spans = detect('See "https://example.com/notes>" today.')

    assert spans == [
        {
            "start": 5,
            "end": 30,
            "label": "URL",
            "text": "https://example.com/notes",
        }
    ]


# Checks that wrapping parentheses stay outside the URL span.
def test_detector_leaves_wrapping_parentheses_around_a_url() -> None:
    spans = detect("See (https://example.com/notes) today.")

    assert spans == [
        {
            "start": 5,
            "end": 30,
            "label": "URL",
            "text": "https://example.com/notes",
        }
    ]


# Checks that wrapping braces stay outside the URL span.
def test_detector_leaves_wrapping_braces_around_a_url() -> None:
    spans = detect("See {https://example.com/notes} today.")

    assert spans == [
        {
            "start": 5,
            "end": 30,
            "label": "URL",
            "text": "https://example.com/notes",
        }
    ]


# Checks that an apostrophe inside a URL stays in the span.
def test_detector_keeps_an_apostrophe_inside_a_url() -> None:
    spans = detect("See https://example.com/it's today.")

    assert spans == [
        {
            "start": 4,
            "end": 28,
            "label": "URL",
            "text": "https://example.com/it's",
        }
    ]


# Checks that a mismatched trailing quote stays inside the URL span.
def test_detector_keeps_a_mismatched_trailing_quote_in_a_url() -> None:
    spans = detect("See “https://example.com/notes\" today.")

    assert spans == [
        {
            "start": 5,
            "end": 31,
            "label": "URL",
            "text": 'https://example.com/notes"',
        }
    ]


# Checks that a space after the opening quote keeps the later quote in the URL span.
def test_detector_keeps_a_trailing_quote_when_a_space_follows_the_opener() -> None:
    spans = detect('See " https://example.com/notes" today.')

    assert spans == [
        {
            "start": 6,
            "end": 32,
            "label": "URL",
            "text": 'https://example.com/notes"',
        }
    ]


# Checks that www. inside a longer ASCII token stays unmatched.
def test_detector_leaves_www_inside_a_longer_token() -> None:
    spans = detect("notwww.example.com")

    assert spans == []


# Checks that https:// inside a longer ASCII token stays unmatched.
def test_detector_leaves_https_inside_a_longer_token() -> None:
    spans = detect("prefixhttps://example.com/notes")

    assert spans == []


# Checks that a URL prefix with nothing left after cleanup stays unmatched.
def test_detector_leaves_an_https_prefix_with_no_remaining_text() -> None:
    spans = detect("See https://. today.")

    assert spans == []


# Checks that https:// after an underscore stays unmatched.
def test_detector_leaves_https_after_an_underscore() -> None:
    spans = detect("prefix_https://example.com/notes")

    assert spans == []


# Checks that www. still matches at a token start, after wrapping marks, and after a non-ASCII letter.
def test_detector_finds_www_urls_at_allowed_left_boundaries() -> None:
    examples = [
        ("www.example.com", 0, 15),
        ("(www.example.com)", 1, 16),
        (",www.example.com", 1, 16),
        ("caféwww.example.com", 4, 19),
    ]

    for paste, start, end in examples:
        spans = detect(paste)
        assert spans == [
            {
                "start": start,
                "end": end,
                "label": "URL",
                "text": "www.example.com",
            }
        ]


# Checks that the detector returns an IP span for an IPv4 address in the paste.
def test_detector_finds_an_ipv4_span() -> None:
    spans = detect("Server is at 192.0.2.1 today.")

    assert spans == [
        {
            "start": 13,
            "end": 22,
            "label": "IP",
            "text": "192.0.2.1",
        }
    ]


# Checks that sentence punctuation after an IPv4 address stays outside the span.
def test_detector_leaves_sentence_punctuation_after_an_ipv4_address() -> None:
    spans = detect("Server is at 192.0.2.1.")

    assert spans == [
        {
            "start": 13,
            "end": 22,
            "label": "IP",
            "text": "192.0.2.1",
        }
    ]


# Checks that the detector returns an IP span for an IPv6 address in the paste.
def test_detector_finds_an_ipv6_span() -> None:
    spans = detect("Server is at 2001:db8::1 today.")

    assert spans == [
        {
            "start": 13,
            "end": 24,
            "label": "IP",
            "text": "2001:db8::1",
        }
    ]


# Checks that an IPv4 writing with a part above 255 stays unmatched.
def test_detector_leaves_an_ipv4_part_above_255() -> None:
    spans = detect("Server is at 999.1.1.1 today.")

    assert spans == []


# Checks that a colon writing that is not a real IPv6 address stays unmatched.
def test_detector_leaves_an_invalid_ipv6_writing() -> None:
    spans = detect("Meet at 12:30:45 today.")

    assert spans == []


# Checks that the detector returns one IP span for an IPv4-mapped IPv6 address.
def test_detector_finds_an_ipv4_mapped_ipv6_span() -> None:
    spans = detect("Mapped ::ffff:192.0.2.1 here.")

    assert spans == [
        {
            "start": 7,
            "end": 23,
            "label": "IP",
            "text": "::ffff:192.0.2.1",
        }
    ]


# Checks that sentence punctuation after an IPv6 address stays outside the span.
def test_detector_leaves_sentence_punctuation_after_an_ipv6_address() -> None:
    spans = detect("Server is at 2001:db8::1.")

    assert spans == [
        {
            "start": 13,
            "end": 24,
            "label": "IP",
            "text": "2001:db8::1",
        }
    ]


# Checks that a URL stays a URL when it contains an IPv4 address.
def test_detector_keeps_url_when_it_contains_an_ipv4_address() -> None:
    spans = detect("See https://192.0.2.1/status today.")

    assert spans == [
        {
            "start": 4,
            "end": 28,
            "label": "URL",
            "text": "https://192.0.2.1/status",
        }
    ]


# Checks that a colon after an IPv6 address stays outside the span.
def test_detector_leaves_a_colon_after_an_ipv6_address() -> None:
    spans = detect("See 2001:db8::1: then stop.")

    assert spans == [
        {
            "start": 4,
            "end": 15,
            "label": "IP",
            "text": "2001:db8::1",
        }
    ]


# Checks that an IPv6 address still matches after a label colon.
def test_detector_finds_an_ipv6_span_after_a_label_colon() -> None:
    spans = detect("src:2001:db8::1")

    assert spans == [
        {
            "start": 4,
            "end": 15,
            "label": "IP",
            "text": "2001:db8::1",
        }
    ]


# Checks that a colon after an IPv4-mapped IPv6 address stays outside the span.
def test_detector_leaves_a_colon_after_an_ipv4_mapped_ipv6_address() -> None:
    spans = detect("Mapped ::ffff:192.0.2.1: next.")

    assert spans == [
        {
            "start": 7,
            "end": 23,
            "label": "IP",
            "text": "::ffff:192.0.2.1",
        }
    ]


# Checks that a compressed IPv6 address that ends with :: still matches.
def test_detector_finds_a_compressed_ipv6_span_ending_with_colons() -> None:
    spans = detect("Network 2001:db8:: here.")

    assert spans == [
        {
            "start": 8,
            "end": 18,
            "label": "IP",
            "text": "2001:db8::",
        }
    ]


# Checks that a port after an IPv4-mapped IPv6 address stays outside the span.
def test_detector_leaves_a_port_after_an_ipv4_mapped_ipv6_address() -> None:
    spans = detect("See ::ffff:192.0.2.1:8080 today.")

    assert spans == [
        {
            "start": 4,
            "end": 20,
            "label": "IP",
            "text": "::ffff:192.0.2.1",
        }
    ]


# Checks that the detector returns a card span for a compact payment card number.
def test_detector_finds_a_compact_payment_card_span() -> None:
    spans = detect("Card 4111111111111111 on file.")

    assert spans == [
        {
            "start": 5,
            "end": 21,
            "label": "CARD",
            "text": "4111111111111111",
        }
    ]


# Checks that the detector finds a spaced payment card number.
def test_detector_finds_a_spaced_payment_card_number() -> None:
    spans = detect("Card 4111 1111 1111 1111 on file.")

    assert spans == [
        {
            "start": 5,
            "end": 24,
            "label": "CARD",
            "text": "4111 1111 1111 1111",
        }
    ]


# Checks that the detector finds a hyphenated payment card number.
def test_detector_finds_a_hyphenated_payment_card_number() -> None:
    spans = detect("Card 4111-1111-1111-1111 on file.")

    assert spans == [
        {
            "start": 5,
            "end": 24,
            "label": "CARD",
            "text": "4111-1111-1111-1111",
        }
    ]


# Checks that the detector finds a 12-digit payment card number.
def test_detector_finds_a_twelve_digit_payment_card_number() -> None:
    spans = detect("Card 501800000009 on file.")

    assert spans == [
        {
            "start": 5,
            "end": 17,
            "label": "CARD",
            "text": "501800000009",
        }
    ]


# Checks that the detector finds other payment card lengths from 13 to 19 digits.
def test_detector_finds_other_payment_card_lengths() -> None:
    examples = [
        ("4222222222222", 0, 13),
        ("378282246310005", 0, 15),
        ("4111111111111111110", 0, 19),
    ]

    for card_number, start, end in examples:
        spans = detect(card_number)
        assert spans == [
            {
                "start": start,
                "end": end,
                "label": "CARD",
                "text": card_number,
            }
        ]


# Checks that the detector finds an American Express card in the 4-6-5 spaced form.
def test_detector_finds_a_spaced_american_express_card_number() -> None:
    spans = detect("Card 3782 822463 10005 on file.")

    assert spans == [
        {
            "start": 5,
            "end": 22,
            "label": "CARD",
            "text": "3782 822463 10005",
        }
    ]


# Checks that a 16-digit value with the wrong Luhn check digit is left unmatched.
def test_detector_leaves_a_card_number_with_the_wrong_luhn_digit() -> None:
    spans = detect("Card 4111111111111112 on file.")

    assert spans == []


# Checks that an 11-digit value stays unmatched, because a payment card number has at least 12 digits.
def test_detector_leaves_an_eleven_digit_value() -> None:
    spans = detect("Card 41111111111 on file.")

    assert spans == []


# Checks that a 20-digit value stays unmatched, because a payment card number has at most 19 digits.
def test_detector_leaves_a_twenty_digit_value() -> None:
    spans = detect("Card 41111111111111111110 on file.")

    assert spans == []


# Checks that sentence punctuation after a payment card number stays outside the span.
def test_detector_leaves_sentence_punctuation_after_a_payment_card_number() -> None:
    spans = detect("Card 4111111111111111.")

    assert spans == [
        {
            "start": 5,
            "end": 21,
            "label": "CARD",
            "text": "4111111111111111",
        }
    ]


# Checks that an email stays an email when part of it looks like a payment card number.
def test_detector_keeps_email_when_it_contains_card_shaped_text() -> None:
    spans = detect("Write to pay4111111111111111@example.com today.")

    assert spans == [
        {
            "start": 9,
            "end": 40,
            "label": "EMAIL",
            "text": "pay4111111111111111@example.com",
        }
    ]


# Checks that a URL stays a URL when it contains a payment card number.
def test_detector_keeps_url_when_it_contains_a_payment_card_number() -> None:
    spans = detect("See https://example.com/pay/4111111111111111 today.")

    assert spans == [
        {
            "start": 4,
            "end": 44,
            "label": "URL",
            "text": "https://example.com/pay/4111111111111111",
        }
    ]


# Checks that a +44 phone number stays a phone when its digits also pass the Luhn check.
def test_detector_keeps_a_plus44_phone_when_its_digits_pass_luhn() -> None:
    spans = detect("Call +44 7700 900007 today.")

    assert spans == [
        {
            "start": 5,
            "end": 20,
            "label": "PHONE",
            "text": "+44 7700 900007",
        }
    ]


# Checks that a 0044 phone number stays a phone when the same writing also passes the Luhn check.
def test_detector_keeps_a_0044_phone_when_its_digits_pass_luhn() -> None:
    spans = detect("Call 0044 7700 900007 today.")

    assert spans == [
        {
            "start": 5,
            "end": 21,
            "label": "PHONE",
            "text": "0044 7700 900007",
        }
    ]


# Checks that a longer Luhn-valid card beats a phone that covers only part of those digits.
def test_detector_labels_a_longer_luhn_card_that_starts_with_a_phone() -> None:
    spans = detect("Card 07700 900123 9 on file.")

    assert spans == [
        {
            "start": 5,
            "end": 19,
            "label": "CARD",
            "text": "07700 900123 9",
        }
    ]


# Checks that two payment card numbers separated by a space are both found.
def test_detector_finds_two_payment_card_numbers_separated_by_a_space() -> None:
    spans = detect("Cards 4111111111111111 5555555555554444 on file.")

    assert spans == [
        {
            "start": 6,
            "end": 22,
            "label": "CARD",
            "text": "4111111111111111",
        },
        {
            "start": 23,
            "end": 39,
            "label": "CARD",
            "text": "5555555555554444",
        },
    ]


# Checks that a payment card number is still found when a CVV follows it.
def test_detector_finds_a_payment_card_number_when_a_cvv_follows() -> None:
    spans = detect("Card 4111111111111111 123 on file.")

    assert spans == [
        {
            "start": 5,
            "end": 21,
            "label": "CARD",
            "text": "4111111111111111",
        }
    ]


# Checks that a payment card number is still found when an expiry date follows it.
def test_detector_finds_a_payment_card_number_when_an_expiry_follows() -> None:
    spans = detect("Card 4111111111111111 12/26 on file.")

    assert spans == [
        {
            "start": 5,
            "end": 21,
            "label": "CARD",
            "text": "4111111111111111",
        }
    ]


# Checks that a 15-digit card is still found when a 4-digit CVV follows it.
def test_detector_finds_a_fifteen_digit_card_when_a_four_digit_cvv_follows() -> None:
    spans = detect("Card 378282246310005 1234 on file.")

    assert spans == [
        {
            "start": 5,
            "end": 20,
            "label": "CARD",
            "text": "378282246310005",
        }
    ]


# Checks that a longer card beats an overlapping NHS number.
def test_detector_labels_a_longer_card_that_overlaps_an_nhs_number() -> None:
    spans = detect("NHS 9434765919 05")

    assert spans == [
        {
            "start": 4,
            "end": 17,
            "label": "CARD",
            "text": "9434765919 05",
        }
    ]


# Checks that a longer spaced card beats an overlapping spaced NHS number.
def test_detector_labels_a_longer_spaced_card_that_overlaps_an_nhs_number() -> None:
    spans = detect("NHS 943 476 5919 05")

    assert spans == [
        {
            "start": 4,
            "end": 19,
            "label": "CARD",
            "text": "943 476 5919 05",
        }
    ]
