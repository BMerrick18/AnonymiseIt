from anonymise_it.anonymise import anonymise


# Checks that a URL in the paste is replaced with [URL].
def test_url_is_replaced_with_url_placeholder() -> None:
    result = anonymise("See https://example.com/notes today.")

    assert result["type"] == "anonymised"
    assert result["text"] == "See [URL] today."


# Checks that anonymise returns the replacement list for the cleaned paste.
def test_anonymise_returns_the_url_replacement_list() -> None:
    result = anonymise("See https://example.com/notes today.")

    assert result["replacements"] == [
        {"original": "https://example.com/notes", "placeholder": "[URL]"},
    ]


# Checks that the same original URL gets the same placeholder within one paste.
def test_same_url_gets_the_same_placeholder() -> None:
    result = anonymise(
        "See https://example.com/notes, then https://example.com/notes again."
    )

    assert result["text"] == "See [URL], then [URL] again."
    assert result["replacements"] == [
        {"original": "https://example.com/notes", "placeholder": "[URL]"},
        {"original": "https://example.com/notes", "placeholder": "[URL]"},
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


# Checks that NHS number replacement from the earlier slice still works.
def test_nhs_number_replacement_still_works() -> None:
    result = anonymise("NHS number 9434765919 on file.")

    assert result["type"] == "anonymised"
    assert result["text"] == "NHS number [NHS_NUMBER] on file."
    assert result["replacements"] == [
        {"original": "9434765919", "placeholder": "[NHS_NUMBER]"},
    ]


# Checks that a paste with earlier identifiers and a URL replaces each with its own placeholder.
def test_email_postcode_phone_ni_number_nhs_number_and_url_are_all_replaced() -> None:
    result = anonymise(
        "Write to ben@example.com at SW1A 1AA, call 07700 900123, NI QQ123456C, NHS 9434765919, see https://example.com/notes."
    )

    assert result["text"] == (
        "Write to [EMAIL] at [POSTCODE], call [PHONE], NI [NI_NUMBER], NHS [NHS_NUMBER], see [URL]."
    )
    assert result["replacements"] == [
        {"original": "ben@example.com", "placeholder": "[EMAIL]"},
        {"original": "SW1A 1AA", "placeholder": "[POSTCODE]"},
        {"original": "07700 900123", "placeholder": "[PHONE]"},
        {"original": "QQ123456C", "placeholder": "[NI_NUMBER]"},
        {"original": "9434765919", "placeholder": "[NHS_NUMBER]"},
        {"original": "https://example.com/notes", "placeholder": "[URL]"},
    ]


# Checks that an email stays [EMAIL] when the domain starts with www.
def test_email_with_www_domain_stays_an_email() -> None:
    result = anonymise("Write to ben@www.example.com today.")

    assert result["type"] == "anonymised"
    assert result["text"] == "Write to [EMAIL] today."
    assert result["replacements"] == [
        {"original": "ben@www.example.com", "placeholder": "[EMAIL]"},
    ]


# Checks that a URL that contains an email is replaced once with [URL].
def test_url_that_contains_an_email_is_replaced_once() -> None:
    result = anonymise("See https://example.com/contact/ben@example.com today.")

    assert result["type"] == "anonymised"
    assert result["text"] == "See [URL] today."
    assert result["replacements"] == [
        {
            "original": "https://example.com/contact/ben@example.com",
            "placeholder": "[URL]",
        },
    ]


# Checks that other written URL forms are replaced with [URL].
def test_other_url_writings_are_replaced_with_url_placeholder() -> None:
    examples = [
        "http://example.com/notes",
        "www.example.com/notes",
        "HTTPS://example.com/notes",
    ]

    for url in examples:
        result = anonymise(f"See {url} today.")
        assert result["text"] == "See [URL] today."
        assert result["replacements"] == [
            {"original": url, "placeholder": "[URL]"},
        ]


# Checks that matching is exact, so differently written URLs stay separate originals.
def test_url_matching_is_exact() -> None:
    result = anonymise("See https://example.com/notes and http://example.com/notes.")

    assert result["text"] == "See [URL] and [URL]."
    assert result["replacements"] == [
        {"original": "https://example.com/notes", "placeholder": "[URL]"},
        {"original": "http://example.com/notes", "placeholder": "[URL]"},
    ]


# Checks that wrapping angle brackets stay around the URL placeholder.
def test_wrapping_angle_brackets_stay_around_the_url_placeholder() -> None:
    result = anonymise("See <https://example.com/notes> today.")

    assert result["type"] == "anonymised"
    assert result["text"] == "See <[URL]> today."
    assert result["replacements"] == [
        {"original": "https://example.com/notes", "placeholder": "[URL]"},
    ]


# Checks that wrapping ASCII quotes stay around the URL placeholder.
def test_wrapping_ascii_quotes_stay_around_the_url_placeholder() -> None:
    result = anonymise('See "https://example.com/notes" today.')

    assert result["type"] == "anonymised"
    assert result["text"] == 'See "[URL]" today.'
    assert result["replacements"] == [
        {"original": "https://example.com/notes", "placeholder": "[URL]"},
    ]


# Checks that wrapping curly quotes stay around the URL placeholder.
def test_wrapping_curly_quotes_stay_around_the_url_placeholder() -> None:
    result = anonymise("See “https://example.com/notes” today.")

    assert result["type"] == "anonymised"
    assert result["text"] == "See “[URL]” today."
    assert result["replacements"] == [
        {"original": "https://example.com/notes", "placeholder": "[URL]"},
    ]


# Checks that a Wikipedia-style URL keeps its balanced closing parenthesis.
def test_wikipedia_url_keeps_its_balanced_closing_parenthesis() -> None:
    result = anonymise(
        "See https://en.wikipedia.org/wiki/Python_(programming_language) today."
    )

    assert result["type"] == "anonymised"
    assert result["text"] == "See [URL] today."
    assert result["replacements"] == [
        {
            "original": "https://en.wikipedia.org/wiki/Python_(programming_language)",
            "placeholder": "[URL]",
        },
    ]


# Checks that an IPv6 URL is replaced with [URL] and keeps its brackets in the original.
def test_ipv6_url_is_replaced_with_url_placeholder() -> None:
    result = anonymise("See https://[::1] today.")

    assert result["type"] == "anonymised"
    assert result["text"] == "See [URL] today."
    assert result["replacements"] == [
        {"original": "https://[::1]", "placeholder": "[URL]"},
    ]


# Checks that a quoted query value stays in the URL original.
def test_quoted_query_value_stays_in_the_url_original() -> None:
    result = anonymise('See https://example.com/?q="x" today.')

    assert result["type"] == "anonymised"
    assert result["text"] == "See [URL] today."
    assert result["replacements"] == [
        {"original": 'https://example.com/?q="x"', "placeholder": "[URL]"},
    ]


# Checks that mixed trailing marks stay in the cleaned paste.
def test_mixed_trailing_marks_stay_after_the_url_placeholder() -> None:
    result = anonymise("See https://example.com/notes>.")

    assert result["type"] == "anonymised"
    assert result["text"] == "See [URL]>."
    assert result["replacements"] == [
        {"original": "https://example.com/notes", "placeholder": "[URL]"},
    ]


# Checks that a wrapping quote and a trailing angle bracket stay around the URL placeholder.
def test_wrapping_quote_and_angle_bracket_stay_around_the_url_placeholder() -> None:
    result = anonymise('See "https://example.com/notes>" today.')

    assert result["type"] == "anonymised"
    assert result["text"] == 'See "[URL]>" today.'
    assert result["replacements"] == [
        {"original": "https://example.com/notes", "placeholder": "[URL]"},
    ]


# Checks that wrapping parentheses stay around the URL placeholder.
def test_wrapping_parentheses_stay_around_the_url_placeholder() -> None:
    result = anonymise("See (https://example.com/notes) today.")

    assert result["type"] == "anonymised"
    assert result["text"] == "See ([URL]) today."
    assert result["replacements"] == [
        {"original": "https://example.com/notes", "placeholder": "[URL]"},
    ]


# Checks that wrapping braces stay around the URL placeholder.
def test_wrapping_braces_stay_around_the_url_placeholder() -> None:
    result = anonymise("See {https://example.com/notes} today.")

    assert result["type"] == "anonymised"
    assert result["text"] == "See {[URL]} today."
    assert result["replacements"] == [
        {"original": "https://example.com/notes", "placeholder": "[URL]"},
    ]


# Checks that an apostrophe inside a URL stays in the replacement original.
def test_apostrophe_inside_a_url_stays_in_the_original() -> None:
    result = anonymise("See https://example.com/it's today.")

    assert result["type"] == "anonymised"
    assert result["text"] == "See [URL] today."
    assert result["replacements"] == [
        {"original": "https://example.com/it's", "placeholder": "[URL]"},
    ]


# Checks that www. inside a longer ASCII token stays in the paste.
def test_www_inside_a_longer_token_stays_in_the_paste() -> None:
    result = anonymise("notwww.example.com")

    assert result["type"] == "anonymised"
    assert result["text"] == "notwww.example.com"
    assert result["replacements"] == []


# Checks that https:// inside a longer ASCII token stays in the paste.
def test_https_inside_a_longer_token_stays_in_the_paste() -> None:
    result = anonymise("prefixhttps://example.com/notes")

    assert result["type"] == "anonymised"
    assert result["text"] == "prefixhttps://example.com/notes"
    assert result["replacements"] == []


# Checks that an https prefix with nothing left after it stays in the paste.
def test_https_prefix_with_no_remaining_text_stays_in_the_paste() -> None:
    result = anonymise("See https://. today.")

    assert result["type"] == "anonymised"
    assert result["text"] == "See https://. today."
    assert result["replacements"] == []


# Checks that https:// after an underscore stays in the paste.
def test_https_after_an_underscore_stays_in_the_paste() -> None:
    result = anonymise("prefix_https://example.com/notes")

    assert result["type"] == "anonymised"
    assert result["text"] == "prefix_https://example.com/notes"
    assert result["replacements"] == []


# Checks that www. URLs still become [URL] at allowed left boundaries.
def test_www_urls_at_allowed_left_boundaries_are_replaced() -> None:
    examples = [
        ("www.example.com", "[URL]"),
        ("(www.example.com)", "([URL])"),
        (",www.example.com", ",[URL]"),
        ("caféwww.example.com", "café[URL]"),
    ]

    for paste, cleaned in examples:
        result = anonymise(paste)
        assert result["text"] == cleaned
        assert result["replacements"] == [
            {"original": "www.example.com", "placeholder": "[URL]"},
        ]
