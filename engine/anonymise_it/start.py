from pathlib import Path


READY_TYPE = "ready"
TOKENIZER_MISSING = "missing"
TOKENIZER_PRESENT = "present"


# Returns the repository root that holds the tokenizer folder.
def repo_root() -> Path:
    return Path(__file__).resolve().parents[2]


# Returns the ModernBERT tokenizer file for this repository.
def tokenizer_file(root: Path | None = None) -> Path:
    chosen_root = repo_root() if root is None else root
    return chosen_root / "tokenizer" / "tokenizer.json"


# Reports that the engine is ready, and whether the tokenizer file is present.
def start_status(root: Path | None = None) -> dict[str, str]:
    tokenizer_state = (
        TOKENIZER_PRESENT if tokenizer_file(root).is_file() else TOKENIZER_MISSING
    )
    return {"type": READY_TYPE, "tokenizer": tokenizer_state}
