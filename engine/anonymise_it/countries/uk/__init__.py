from anonymise_it.countries.uk.emails import find_email_spans


# Finds identifier spans from the UK rules that exist so far.
def find_uk_rule_spans(paste: str) -> list[dict[str, int | str]]:
    return find_email_spans(paste)
