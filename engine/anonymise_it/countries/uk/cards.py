import re

CARD_LABEL = "CARD"
# Compact, spaced, or hyphenated payment card numbers are 12 to 19 digits.
CARD_PATTERN = re.compile(r"(?<!\d)\d(?:[ -]?\d){11,18}(?!\d)")


# True when the digits pass the Luhn check used by payment card numbers.
def card_number_is_valid(digits: str) -> bool:
    total = 0
    for index, character in enumerate(reversed(digits)):
        digit = int(character)
        if index % 2 == 1:
            digit *= 2
            if digit > 9:
                digit -= 9
        total += digit
    return total % 10 == 0


# Keeps only the digits from a payment card number writing.
def card_number_digits(card_number: str) -> str:
    return card_number.replace(" ", "").replace("-", "")


# Returns the prefix of a card writing that contains the given number of digits.
def card_writing_with_digit_count(card_number: str, digit_count: int) -> str:
    seen_digits = 0
    for index, character in enumerate(card_number):
        if character.isdigit():
            seen_digits += 1
            if seen_digits == digit_count:
                return card_number[: index + 1]
    return card_number


# Returns the longest Luhn-valid card writing at the start of a candidate.
def longest_valid_card_writing(candidate: str) -> str | None:
    digit_count = len(card_number_digits(candidate))
    for length in range(digit_count, 11, -1):
        writing = card_writing_with_digit_count(candidate, length)
        if card_number_is_valid(card_number_digits(writing)):
            return writing
    return None


# Finds payment card numbers in the paste and returns their spans.
def find_card_spans(paste: str) -> list[dict[str, int | str]]:
    spans: list[dict[str, int | str]] = []
    for match in CARD_PATTERN.finditer(paste):
        card_number = longest_valid_card_writing(match.group())
        if card_number is None:
            continue
        spans.append(
            {
                "start": match.start(),
                "end": match.start() + len(card_number),
                "label": CARD_LABEL,
                "text": card_number,
            }
        )
    return spans
