from anonymise_it.detect import detect


# Checks that overlapping phone and NHS spans become one combined stretch.
def test_detector_combines_overlapping_phone_and_nhs_spans() -> None:
    spans = detect("Call 07700 943 476 5919 today.")

    assert spans == [
        {
            "start": 5,
            "end": 23,
            "label": "PHONE",
            "text": "07700 943 476 5919",
        }
    ]


# Checks that an overlapping IP and card become one stretch labelled by the longer card.
def test_detector_combines_overlapping_ip_and_card_into_card_stretch() -> None:
    spans = detect("192.0.2.0 4111111111111111")

    assert spans == [
        {
            "start": 0,
            "end": 26,
            "label": "CARD",
            "text": "192.0.2.0 4111111111111111",
        }
    ]


# Checks that a shorter overlapping IP and card keep the leftover paste after the combined stretch.
def test_detector_combines_the_second_overlapping_ip_and_card_example() -> None:
    spans = detect("192.0.2.10 4111111111111111")

    assert spans == [
        {
            "start": 0,
            "end": 22,
            "label": "CARD",
            "text": "192.0.2.10 41111111111",
        }
    ]


# Checks that three overlapping UK-rule spans become one combined stretch.
def test_detector_combines_three_overlapping_spans_into_one_stretch() -> None:
    spans = detect("192.0.2.0 07700 900123 9")

    assert spans == [
        {
            "start": 0,
            "end": 24,
            "label": "CARD",
            "text": "192.0.2.0 07700 900123 9",
        }
    ]


# Checks that spans that only touch, with no shared character, stay separate.
def test_detector_keeps_touching_postcode_and_phone_spans_separate() -> None:
    spans = detect("SW1A 1AA(07700 900123)")

    assert spans == [
        {
            "start": 0,
            "end": 8,
            "label": "POSTCODE",
            "text": "SW1A 1AA",
        },
        {
            "start": 8,
            "end": 22,
            "label": "PHONE",
            "text": "(07700 900123)",
        },
    ]


# Checks that an NHS number beats a phone that covers the same digits.
def test_detector_keeps_nhs_label_when_a_phone_covers_the_same_digits() -> None:
    spans = detect("NHS number 0123456789 on file.")

    assert spans == [
        {
            "start": 11,
            "end": 21,
            "label": "NHS_NUMBER",
            "text": "0123456789",
        }
    ]


# Checks that an email beats a URL of the same length.
def test_detector_keeps_email_when_a_url_covers_the_same_characters() -> None:
    spans = detect("www.a@b.co")

    assert spans == [
        {
            "start": 0,
            "end": 10,
            "label": "EMAIL",
            "text": "www.a@b.co",
        }
    ]


# Checks that an email beats an overlapping postcode.
def test_detector_keeps_email_when_it_overlaps_a_postcode() -> None:
    spans = detect("m1 1aa@example.com")

    assert spans == [
        {
            "start": 0,
            "end": 18,
            "label": "EMAIL",
            "text": "m1 1aa@example.com",
        }
    ]
