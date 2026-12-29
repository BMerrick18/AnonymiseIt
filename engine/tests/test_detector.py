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
