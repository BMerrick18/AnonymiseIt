import json
import subprocess
import sys
from pathlib import Path

from anonymise_it.start import start_status


ENGINE_ROOT = Path(__file__).resolve().parents[1]


# Starts the engine process and returns the first JSON line it writes.
def read_engine_start_message() -> dict[str, str]:
    process = subprocess.Popen(
        [sys.executable, "-m", "anonymise_it"],
        cwd=ENGINE_ROOT,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    assert process.stdout is not None
    assert process.stdin is not None

    ready_line = process.stdout.readline()
    process.stdin.close()
    process.wait(timeout=5)
    return json.loads(ready_line)


# Starts the engine process and checks that it announces it is ready.
def test_engine_process_writes_ready_json() -> None:
    assert read_engine_start_message()["type"] == "ready"


# Checks that the engine process reports the tokenizer start result.
def test_engine_process_reports_tokenizer_start_result() -> None:
    assert read_engine_start_message() == start_status()
