from collections.abc import Iterator
from pathlib import Path

import pytest
from test_engine_start import read_engine_start_message

from anonymise_it.start import start_status

REPO_ROOT = Path(__file__).resolve().parents[2]
TOKENIZER_FILE = REPO_ROOT / "tokenizer" / "tokenizer.json"
HIDDEN_TOKENIZER_FILE = TOKENIZER_FILE.with_name("tokenizer.json.pytest-hidden")


# Checks that a missing tokenizer file is reported as a missing-tokenizer result.
def test_missing_tokenizer_result(tmp_path: Path) -> None:
    assert start_status(tmp_path) == {
        "type": "ready",
        "tokenizer": "missing",
        "model": "missing",
    }


# Hides the real tokenizer file for one test, then puts it back.
@pytest.fixture
def hidden_tokenizer() -> Iterator[None]:
    TOKENIZER_FILE.rename(HIDDEN_TOKENIZER_FILE)
    try:
        yield
    finally:
        if HIDDEN_TOKENIZER_FILE.is_file() and not TOKENIZER_FILE.is_file():
            HIDDEN_TOKENIZER_FILE.rename(TOKENIZER_FILE)


# Starts the engine process with the tokenizer absent and checks the ready line.
def test_engine_process_reports_missing_tokenizer(hidden_tokenizer: None) -> None:
    ready = read_engine_start_message()
    assert ready["type"] == "ready"
    assert ready["tokenizer"] == "missing"
