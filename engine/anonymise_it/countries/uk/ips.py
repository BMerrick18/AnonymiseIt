import ipaddress
import re

IP_LABEL = "IP"
# Four dotted IPv4 parts. Each part is checked as a real address after the match.
IPV4_PATTERN = re.compile(r"(?<![\d.])(?:\d{1,3}\.){3}\d{1,3}(?!\d)(?!\.\d)")
# Hex digits, colons, and dots. A match may start after a label colon.
# A real IPv6 writing is checked after the match.
IPV6_PATTERN = re.compile(
    r"(?<![0-9A-Za-z.])[0-9A-Fa-f:]*:[0-9A-Fa-f:.]*(?![0-9A-Za-z:])"
)


# True when the text is a real IPv4 or IPv6 address.
def ip_address_is_valid(text: str) -> bool:
    try:
        ipaddress.ip_address(text)
    except ValueError:
        return False
    return True


# Builds one IP span from a match.
def ip_span(start: int, text: str) -> dict[str, int | str]:
    return {
        "start": start,
        "end": start + len(text),
        "label": IP_LABEL,
        "text": text,
    }


# Adds a span when the matched text is a real IP address.
def add_ip_span_if_valid(
    spans: list[dict[str, int | str]],
    start: int,
    text: str,
) -> None:
    if ip_address_is_valid(text):
        spans.append(ip_span(start, text))


# Drops a trailing sentence period from an IPv6 candidate.
def ipv6_candidate_without_trailing_dots(text: str) -> str:
    return text.rstrip(".")


# Drops trailing colons while the IPv6 candidate is not a real address.
def ipv6_candidate_without_invalid_trailing_colons(text: str) -> str:
    candidate = text
    while (
        candidate
        and not ip_address_is_valid(candidate)
        and candidate.endswith(":")
    ):
        candidate = candidate[:-1]
    return candidate


# Drops a trailing :port from an invalid IPv6 candidate when the remainder is a real address.
def ipv6_candidate_without_invalid_trailing_port(text: str) -> str:
    if ip_address_is_valid(text):
        return text
    colon_at = text.rfind(":")
    if colon_at == -1:
        return text
    port = text[colon_at + 1 :]
    if not port.isdigit():
        return text
    remainder = text[:colon_at]
    if ip_address_is_valid(remainder):
        return remainder
    return text


# Drops trailing dots, invalid trailing colons, and an invalid trailing :port from an IPv6 candidate.
def cleaned_ipv6_candidate(text: str) -> str:
    without_dots = ipv6_candidate_without_trailing_dots(text)
    without_colons = ipv6_candidate_without_invalid_trailing_colons(without_dots)
    return ipv6_candidate_without_invalid_trailing_port(without_colons)


# Finds IP addresses in the paste and returns their spans.
def find_ip_spans(paste: str) -> list[dict[str, int | str]]:
    spans: list[dict[str, int | str]] = []
    for match in IPV4_PATTERN.finditer(paste):
        add_ip_span_if_valid(spans, match.start(), match.group())
    for match in IPV6_PATTERN.finditer(paste):
        text = cleaned_ipv6_candidate(match.group())
        add_ip_span_if_valid(spans, match.start(), text)
    return spans
