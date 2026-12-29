from pathlib import Path

READY_TYPE = "ready"
TOKENIZER_MISSING = "missing"
TOKENIZER_PRESENT = "present"
MODEL_MISSING = "missing"
MODEL_PRESENT = "present"


# Returns the repository root that holds the tokenizer folder.
def repo_root() -> Path:
    return Path(__file__).resolve().parents[2]


# Returns the ModernBERT tokenizer file for this repository.
def tokenizer_file(root: Path | None = None) -> Path:
    chosen_root = repo_root() if root is None else root
    return chosen_root / "tokenizer" / "tokenizer.json"


# Returns the identifier model file for this repository.
def model_file(root: Path | None = None) -> Path:
    chosen_root = repo_root() if root is None else root
    return chosen_root / "models" / "model.onnx"


# Reports that the engine is ready, and whether the tokenizer and model files are present.
def start_status(root: Path | None = None) -> dict[str, str]:
    tokenizer_state = (
        TOKENIZER_PRESENT if tokenizer_file(root).is_file() else TOKENIZER_MISSING
    )
    model_state = MODEL_PRESENT if model_file(root).is_file() else MODEL_MISSING
    return {
        "type": READY_TYPE,
        "tokenizer": tokenizer_state,
        "model": model_state,
    }
