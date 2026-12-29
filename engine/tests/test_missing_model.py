from pathlib import Path

from anonymise_it.start import start_status


# Checks that a missing model file is reported while the engine is still ready.
def test_missing_model_result(tmp_path: Path) -> None:
    tokenizer_folder = tmp_path / "tokenizer"
    tokenizer_folder.mkdir()
    (tokenizer_folder / "tokenizer.json").write_text("{}", encoding="utf-8")

    assert start_status(tmp_path) == {
        "type": "ready",
        "tokenizer": "present",
        "model": "missing",
    }
