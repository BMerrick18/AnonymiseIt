from anonymise_it.anonymise import anonymise


# A small fake detector for engine anonymise tests. The running app never loads it.
def fake_name_detector(paste: str) -> list[dict[str, int | str]]:
    start = paste.index("John")
    return [
        {
            "start": start,
            "end": start + 4,
            "label": "NAME",
            "text": "John",
        }
    ]


# Checks that an email in the paste is replaced with [EMAIL].
def test_email_is_replaced_with_email_placeholder() -> None:
    result = anonymise("Write to ben@example.com today.")

    assert result["type"] == "anonymised"
    assert result["text"] == "Write to [EMAIL] today."


# Checks that anonymise returns the replacement list for the cleaned paste.
def test_anonymise_returns_the_replacement_list() -> None:
    result = anonymise("Write to ben@example.com today.")

    assert result["replacements"] == [
        {"original": "ben@example.com", "placeholder": "[EMAIL]"},
    ]


# Checks that the same original email gets the same placeholder within one paste.
def test_same_email_gets_the_same_placeholder() -> None:
    result = anonymise("Mail ben@example.com, then mail ben@example.com again.")

    assert result["text"] == "Mail [EMAIL], then mail [EMAIL] again."
    assert result["replacements"] == [
        {"original": "ben@example.com", "placeholder": "[EMAIL]"},
        {"original": "ben@example.com", "placeholder": "[EMAIL]"},
    ]


# Checks that matching is exact and case-sensitive, so differently cased emails stay separate originals.
def test_email_matching_is_exact_and_case_sensitive() -> None:
    result = anonymise("Mail Ben@example.com and ben@example.com.")

    assert result["text"] == "Mail [EMAIL] and [EMAIL]."
    assert result["replacements"] == [
        {"original": "Ben@example.com", "placeholder": "[EMAIL]"},
        {"original": "ben@example.com", "placeholder": "[EMAIL]"},
    ]


# Checks that a paste with no email is returned unchanged.
def test_paste_without_email_is_unchanged() -> None:
    result = anonymise("Patient lives in Leeds.")

    assert result["type"] == "anonymised"
    assert result["text"] == "Patient lives in Leeds."
    assert result["replacements"] == []


# Checks that engine anonymise tests can swap in a fake detector.
def test_anonymise_uses_the_detector_it_is_given() -> None:
    result = anonymise("John lives in Leeds.", detector=fake_name_detector)

    assert result["text"] == "[NAME] lives in Leeds."
    assert result["replacements"] == [
        {"original": "John", "placeholder": "[NAME]"},
    ]
