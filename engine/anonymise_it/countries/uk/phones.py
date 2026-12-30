import re

PHONE_LABEL = "PHONE"

# Spaces, hyphens, dots, and brackets may sit between phone-number digits.
PHONE_SEPARATOR = r"[\s().-]*"

# Spaces, hyphens, and dots between digits, without brackets.
PLAIN_PHONE_SEPARATOR = r"[\s.-]*"

# A national UK number: 10 or 11 digits starting with 0.
NATIONAL_PHONE = rf"0\d(?:{PHONE_SEPARATOR}\d){{8,9}}"

# National digits with brackets kept out of the separators, for a full wrap.
NATIONAL_PHONE_WITHOUT_BRACKET_SEPARATORS = rf"0\d(?:{PLAIN_PHONE_SEPARATOR}\d){{8,9}}"

# (020) 7946 0958, (0161) 496 0000, (01632) 960999, and (07700) 900123.
BRACKETED_AREA_PHONE = (
    rf"\(0\d\){PLAIN_PHONE_SEPARATOR}\d(?:{PHONE_SEPARATOR}\d){{7,8}}"
    rf"|\(0\d\d\){PLAIN_PHONE_SEPARATOR}\d(?:{PHONE_SEPARATOR}\d){{6,7}}"
    rf"|\(0\d\d\d\){PLAIN_PHONE_SEPARATOR}\d(?:{PHONE_SEPARATOR}\d){{5,6}}"
    rf"|\(0\d\d\d\d\){PLAIN_PHONE_SEPARATOR}\d(?:{PHONE_SEPARATOR}\d){{4,5}}"
)

# Digits after +44, 0044, or 00 44, including an optional trunk 0.
INTERNATIONAL_PHONE_REST = (
    rf"{PHONE_SEPARATOR}0?{PHONE_SEPARATOR}\d(?:{PHONE_SEPARATOR}\d){{8,9}}"
)

# +44 7700 900123, 0044 7700 900123, and 00 44 7700 900123.
INTERNATIONAL_PHONE = rf"(?:\+|00{PHONE_SEPARATOR})44{INTERNATIONAL_PHONE_REST}"

# (+44) 7700 900123, (0044) 7700 900123, and (00 44) 7700 900123.
BRACKETED_INTERNATIONAL_PREFIX_PHONE = (
    rf"\((?:\+|00{PLAIN_PHONE_SEPARATOR})44\){INTERNATIONAL_PHONE_REST}"
)

# Digits inside a wrap after a country code, with the trunk 0 or without it.
WRAPPED_PHONE_AFTER_COUNTRY_CODE = (
    rf"(?:{NATIONAL_PHONE_WITHOUT_BRACKET_SEPARATORS}"
    rf"|\d(?:{PLAIN_PHONE_SEPARATOR}\d){{8,9}})"
)

# +44 (07700 900123), +44 (7700 900123), and 0044 (07700 900123).
INTERNATIONAL_WRAPPED_NATIONAL_PHONE = (
    rf"(?:\+|00{PLAIN_PHONE_SEPARATOR})44"
    rf"{PLAIN_PHONE_SEPARATOR}\({WRAPPED_PHONE_AFTER_COUNTRY_CODE}\)"
)

# (+44) (07700 900123), (0044) (07700 900123), and (00 44) (07700 900123).
BRACKETED_INTERNATIONAL_PREFIX_WRAPPED_NATIONAL_PHONE = (
    rf"\((?:\+|00{PLAIN_PHONE_SEPARATOR})44\)"
    rf"{PLAIN_PHONE_SEPARATOR}\({WRAPPED_PHONE_AFTER_COUNTRY_CODE}\)"
)

# International digits inside a full wrap, with an optional (0) after 44.
WRAPPED_INTERNATIONAL_PHONE = (
    rf"(?:\+|00{PLAIN_PHONE_SEPARATOR})44"
    rf"{PLAIN_PHONE_SEPARATOR}(?:\(0\)|0)?{PLAIN_PHONE_SEPARATOR}"
    rf"\d(?:{PLAIN_PHONE_SEPARATOR}\d){{8,9}}"
)

# Phone writings that do not wrap the whole number in brackets.
UNWRAPPED_PHONE = (
    rf"(?:{BRACKETED_INTERNATIONAL_PREFIX_WRAPPED_NATIONAL_PHONE}"
    rf"|{INTERNATIONAL_WRAPPED_NATIONAL_PHONE}|{BRACKETED_INTERNATIONAL_PREFIX_PHONE}"
    rf"|{INTERNATIONAL_PHONE}|{BRACKETED_AREA_PHONE}|{NATIONAL_PHONE})"
)

# A whole number wrapped as (07700 900123) or (+44 7700 900123).
WRAPPED_PHONE = (
    rf"\((?:{WRAPPED_INTERNATIONAL_PHONE}|{NATIONAL_PHONE_WITHOUT_BRACKET_SEPARATORS})\)"
)

PHONE_PATTERN = re.compile(rf"(?<!\d)(?:{WRAPPED_PHONE}|{UNWRAPPED_PHONE})(?!\d)")


# Finds UK phone numbers in the paste and returns their spans.
def find_phone_spans(paste: str) -> list[dict[str, int | str]]:
    spans: list[dict[str, int | str]] = []
    for match in PHONE_PATTERN.finditer(paste):
        spans.append(
            {
                "start": match.start(),
                "end": match.end(),
                "label": PHONE_LABEL,
                "text": match.group(),
            }
        )
    return spans
