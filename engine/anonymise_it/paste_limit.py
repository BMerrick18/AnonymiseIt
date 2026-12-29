from tokenizers import CompiledTokenizer, Tokenizer

from anonymise_it.start import tokenizer_file

TOKEN_LIMIT = 2048
APPROXIMATE_CHARACTER_COUNT = 7000

_compiled_tokenizer = None


# Loads the ModernBERT tokenizer once and keeps the compiled copy.
def compiled_tokenizer() -> CompiledTokenizer:
    global _compiled_tokenizer
    if _compiled_tokenizer is None:
        tokenizer = Tokenizer.from_file(str(tokenizer_file()))
        _compiled_tokenizer = tokenizer.compile()
    return _compiled_tokenizer


# Counts paste tokens, including the two special tokens the model adds.
def paste_token_count(paste: str) -> int:
    encoding = compiled_tokenizer().encode(
        paste,
        add_special_tokens=True,
        truncation=None,
    )
    return len(encoding.ids)
