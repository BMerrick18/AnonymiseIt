from anonymise_it.paste_limit import TOKEN_LIMIT, paste_token_count

TOO_LONG = "too_long"
WITHIN_LIMIT = "within_limit"


# Rejects a paste over the token limit. Detection comes in later tickets.
def anonymise(paste: str) -> dict[str, str | int]:
    token_count = paste_token_count(paste)
    if token_count > TOKEN_LIMIT:
        return {
            "type": TOO_LONG,
            "token_count": token_count,
            "token_limit": TOKEN_LIMIT,
        }
    return {"type": WITHIN_LIMIT, "token_count": token_count}
