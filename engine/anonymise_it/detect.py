from anonymise_it.countries.uk import find_uk_rule_spans


# Finds identifier spans in the paste. Rules run first. The model comes later.
def detect(paste: str) -> list[dict[str, int | str]]:
    return find_uk_rule_spans(paste)
