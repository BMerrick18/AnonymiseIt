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
