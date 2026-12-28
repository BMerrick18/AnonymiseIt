import json
import subprocess
import sys
from pathlib import Path


ENGINE_ROOT = Path(__file__).resolve().parents[1]


# Starts the engine process and checks that it announces it is ready.
def test_engine_process_writes_ready_json() -> None:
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

    assert json.loads(ready_line) == {"type": "ready"}
