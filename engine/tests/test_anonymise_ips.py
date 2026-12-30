from anonymise_it.anonymise import anonymise


# Checks that an IPv4 address in the paste is replaced with [IP].
def test_ipv4_is_replaced_with_ip_placeholder() -> None:
    result = anonymise("Server is at 192.0.2.1 today.")

    assert result["type"] == "anonymised"
    assert result["text"] == "Server is at [IP] today."


# Checks that an IPv6 address in the paste is replaced with [IP].
def test_ipv6_is_replaced_with_ip_placeholder() -> None:
    result = anonymise("Server is at 2001:db8::1 today.")

    assert result["type"] == "anonymised"
    assert result["text"] == "Server is at [IP] today."
    assert result["replacements"] == [
        {"original": "2001:db8::1", "placeholder": "[IP]"},
    ]


# Checks that a port after an IPv4 address stays in the paste.
def test_port_after_an_ipv4_address_stays_in_the_paste() -> None:
    result = anonymise("Server is at 192.0.2.1:8080 today.")

    assert result["type"] == "anonymised"
    assert result["text"] == "Server is at [IP]:8080 today."
    assert result["replacements"] == [
        {"original": "192.0.2.1", "placeholder": "[IP]"},
    ]


# Checks that a CIDR prefix after an IPv4 address stays in the paste.
def test_cidr_prefix_after_an_ipv4_address_stays_in_the_paste() -> None:
    result = anonymise("Network 192.0.2.0/24 is listed.")

    assert result["type"] == "anonymised"
    assert result["text"] == "Network [IP]/24 is listed."
    assert result["replacements"] == [
        {"original": "192.0.2.0", "placeholder": "[IP]"},
    ]


# Checks that a URL stays [URL] when it contains an IPv4 address.
def test_url_with_an_ipv4_address_stays_a_url() -> None:
    result = anonymise("See https://192.0.2.1/status today.")

    assert result["type"] == "anonymised"
    assert result["text"] == "See [URL] today."
    assert result["replacements"] == [
        {"original": "https://192.0.2.1/status", "placeholder": "[URL]"},
    ]


# Checks that a URL stays [URL] when it contains an IPv6 address.
def test_url_with_an_ipv6_address_stays_a_url() -> None:
    result = anonymise("See https://[2001:db8::1]/status today.")

    assert result["type"] == "anonymised"
    assert result["text"] == "See [URL] today."
    assert result["replacements"] == [
        {"original": "https://[2001:db8::1]/status", "placeholder": "[URL]"},
    ]


# Checks that an IPv4-mapped IPv6 address is replaced once with [IP].
def test_ipv4_mapped_ipv6_is_replaced_once() -> None:
    result = anonymise("Mapped ::ffff:192.0.2.1 here.")

    assert result["type"] == "anonymised"
    assert result["text"] == "Mapped [IP] here."
    assert result["replacements"] == [
        {"original": "::ffff:192.0.2.1", "placeholder": "[IP]"},
    ]


# Checks that a colon after an IPv6 address stays in the paste.
def test_colon_after_an_ipv6_address_stays_in_the_paste() -> None:
    result = anonymise("See 2001:db8::1: then stop.")

    assert result["type"] == "anonymised"
    assert result["text"] == "See [IP]: then stop."
    assert result["replacements"] == [
        {"original": "2001:db8::1", "placeholder": "[IP]"},
    ]


# Checks that an IPv6 address after a label colon is replaced with [IP].
def test_ipv6_after_a_label_colon_is_replaced() -> None:
    result = anonymise("src:2001:db8::1")

    assert result["type"] == "anonymised"
    assert result["text"] == "src:[IP]"
    assert result["replacements"] == [
        {"original": "2001:db8::1", "placeholder": "[IP]"},
    ]


# Checks that a colon after an IPv4-mapped IPv6 address stays in the paste.
def test_colon_after_an_ipv4_mapped_ipv6_address_stays_in_the_paste() -> None:
    result = anonymise("Mapped ::ffff:192.0.2.1: next.")

    assert result["type"] == "anonymised"
    assert result["text"] == "Mapped [IP]: next."
    assert result["replacements"] == [
        {"original": "::ffff:192.0.2.1", "placeholder": "[IP]"},
    ]


# Checks that a port after an IPv4-mapped IPv6 address stays in the paste.
def test_port_after_an_ipv4_mapped_ipv6_address_stays_in_the_paste() -> None:
    result = anonymise("See ::ffff:192.0.2.1:8080 today.")

    assert result["type"] == "anonymised"
    assert result["text"] == "See [IP]:8080 today."
    assert result["replacements"] == [
        {"original": "::ffff:192.0.2.1", "placeholder": "[IP]"},
    ]


# Checks that a compressed IPv6 address that ends with :: is replaced with [IP].
def test_compressed_ipv6_ending_with_colons_is_replaced() -> None:
    result = anonymise("Network 2001:db8:: here.")

    assert result["type"] == "anonymised"
    assert result["text"] == "Network [IP] here."
    assert result["replacements"] == [
        {"original": "2001:db8::", "placeholder": "[IP]"},
    ]


# Checks that an out-of-range IPv4 writing stays in the paste.
def test_out_of_range_ipv4_stays_in_the_paste() -> None:
    result = anonymise("Server is at 999.1.1.1 today.")

    assert result["type"] == "anonymised"
    assert result["text"] == "Server is at 999.1.1.1 today."
    assert result["replacements"] == []


# Checks that matching is exact, so differently written IP addresses stay separate originals.
def test_ip_matching_is_exact() -> None:
    result = anonymise("See 192.0.2.1 and 2001:db8::1.")

    assert result["text"] == "See [IP] and [IP]."
    assert result["replacements"] == [
        {"original": "192.0.2.1", "placeholder": "[IP]"},
        {"original": "2001:db8::1", "placeholder": "[IP]"},
    ]


# Checks that anonymise returns the replacement list for the cleaned paste.
def test_anonymise_returns_the_ip_replacement_list() -> None:
    result = anonymise("Server is at 192.0.2.1 today.")

    assert result["replacements"] == [
        {"original": "192.0.2.1", "placeholder": "[IP]"},
    ]


# Checks that the same original IP address gets the same placeholder within one paste.
def test_same_ip_gets_the_same_placeholder() -> None:
    result = anonymise("Server is at 192.0.2.1, then 192.0.2.1 again.")

    assert result["text"] == "Server is at [IP], then [IP] again."
    assert result["replacements"] == [
        {"original": "192.0.2.1", "placeholder": "[IP]"},
        {"original": "192.0.2.1", "placeholder": "[IP]"},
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


# Checks that URL replacement from the earlier slice still works.
def test_url_replacement_still_works() -> None:
    result = anonymise("See https://example.com/notes today.")

    assert result["type"] == "anonymised"
    assert result["text"] == "See [URL] today."
    assert result["replacements"] == [
        {"original": "https://example.com/notes", "placeholder": "[URL]"},
    ]


# Checks that a paste with earlier identifiers and an IP replaces each with its own placeholder.
def test_earlier_identifiers_and_ip_are_all_replaced() -> None:
    result = anonymise(
        "Write to ben@example.com at SW1A 1AA, call 07700 900123, NI QQ123456C, NHS 9434765919, see https://example.com/notes, server 192.0.2.1."
    )

    assert result["text"] == (
        "Write to [EMAIL] at [POSTCODE], call [PHONE], NI [NI_NUMBER], NHS [NHS_NUMBER], see [URL], server [IP]."
    )
    assert result["replacements"] == [
        {"original": "ben@example.com", "placeholder": "[EMAIL]"},
        {"original": "SW1A 1AA", "placeholder": "[POSTCODE]"},
        {"original": "07700 900123", "placeholder": "[PHONE]"},
        {"original": "QQ123456C", "placeholder": "[NI_NUMBER]"},
        {"original": "9434765919", "placeholder": "[NHS_NUMBER]"},
        {"original": "https://example.com/notes", "placeholder": "[URL]"},
        {"original": "192.0.2.1", "placeholder": "[IP]"},
    ]
