from pathlib import Path

from tokenizers import CompiledTokenizer, Tokenizer

from anonymise_it.anonymise import anonymise

TOKENIZER_FILE = Path(__file__).resolve().parents[2] / "tokenizer" / "tokenizer.json"


# Loads the shipped ModernBERT tokenizer used as the independent token count.
def modernbert_tokenizer() -> CompiledTokenizer:
    return Tokenizer.from_file(str(TOKENIZER_FILE)).compile()


# Counts tokens with the shipped ModernBERT tokenizer, including special tokens.
def modernbert_token_count(paste: str) -> int:
    encoding = modernbert_tokenizer().encode(
        paste,
        add_special_tokens=True,
        truncation=None,
    )
    return len(encoding.ids)


# Builds a paste whose ModernBERT token count, including special tokens, is exact.
def paste_with_token_count(token_count: int) -> str:
    compiled = modernbert_tokenizer()

    # Counts tokens for one candidate paste.
    def count(paste: str) -> int:
        encoding = compiled.encode(paste, add_special_tokens=True, truncation=None)
        return len(encoding.ids)

    paste = ""
    while count(paste) < token_count:
        paste += "a "
    while paste and count(paste) > token_count:
        paste = paste[:-1]
    if count(paste) < token_count:
        paste += " b"
    return paste


# Checks that a paste over 2048 tokens is rejected with the count and the limit.
def test_paste_over_token_limit_returns_too_long_result() -> None:
    paste = "word " * 3000
    result = anonymise(paste)

    assert result["type"] == "too_long"
    assert result["token_limit"] == 2048
    assert result["token_count"] == modernbert_token_count(paste)
    assert result["token_count"] > 2048


# Checks that a paste within the token limit is not rejected by this cap.
def test_paste_within_token_limit_is_not_rejected() -> None:
    result = anonymise("Patient lives in Leeds.")

    assert result["type"] != "too_long"


# Checks that a paste of exactly 2048 tokens is still accepted.
def test_paste_of_2048_tokens_is_not_rejected() -> None:
    paste = paste_with_token_count(2048)
    assert modernbert_token_count(paste) == 2048

    result = anonymise(paste)

    assert result["type"] != "too_long"


# Checks that a paste of 2049 tokens is rejected with that count and the limit.
def test_paste_of_2049_tokens_returns_too_long_result() -> None:
    paste = paste_with_token_count(2049)
    assert modernbert_token_count(paste) == 2049

    result = anonymise(paste)

    assert result == {
        "type": "too_long",
        "token_count": 2049,
        "token_limit": 2048,
    }
