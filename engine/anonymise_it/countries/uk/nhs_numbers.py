import re

NHS_NUMBER_LABEL = "NHS_NUMBER"
NHS_NUMBER_PATTERN = re.compile(r"(?<!\d)\d{3}[ -]?\d{3}[ -]?\d{4}(?!\d)")
NHS_DIGIT_WEIGHTS = (10, 9, 8, 7, 6, 5, 4, 3, 2)


# True when the 10 digits pass the NHS Number modulus 11 check.
def nhs_number_is_valid(digits: str) -> bool:
    weighted_total = 0
    for index, weight in enumerate(NHS_DIGIT_WEIGHTS):
        weighted_total += int(digits[index]) * weight
    check_digit = 11 - (weighted_total % 11)
    if check_digit == 11:
        check_digit = 0
    if check_digit == 10:
        return False
    return check_digit == int(digits[9])


# Keeps only the digits from an NHS number writing.
def nhs_number_digits(nhs_number: str) -> str:
    return nhs_number.replace(" ", "").replace("-", "")


# Finds NHS numbers in the paste and returns their spans.
def find_nhs_number_spans(paste: str) -> list[dict[str, int | str]]:
    spans: list[dict[str, int | str]] = []
    for match in NHS_NUMBER_PATTERN.finditer(paste):
        nhs_number = match.group()
        if not nhs_number_is_valid(nhs_number_digits(nhs_number)):
            continue
        spans.append(
            {
                "start": match.start(),
                "end": match.end(),
                "label": NHS_NUMBER_LABEL,
                "text": nhs_number,
            }
        )
    return spans
