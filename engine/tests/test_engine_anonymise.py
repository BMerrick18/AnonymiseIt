import json
import subprocess
import sys

from test_engine_start import ENGINE_ROOT


# Starts the engine, sends one anonymise request, and returns the JSON result.
def read_anonymise_result(
    paste: str,
) -> dict[str, str | int | list[dict[str, str]]]:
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

    process.stdout.readline()
    process.stdin.write(json.dumps({"type": "anonymise", "text": paste}) + "\n")
    process.stdin.flush()
    result_line = process.stdout.readline()
    process.stdin.close()
    process.wait(timeout=5)
    return json.loads(result_line)


# Checks that the engine process rejects a paste over the token limit.
def test_engine_process_rejects_paste_over_token_limit() -> None:
    result = read_anonymise_result("word " * 3000)

    assert result["type"] == "too_long"
    assert result["token_limit"] == 2048
    assert result["token_count"] > 2048


# Checks that the engine process replaces an email and returns the replacement list.
def test_engine_process_anonymises_an_email() -> None:
    result = read_anonymise_result("Write to ben@example.com today.")

    assert result["type"] == "anonymised"
    assert result["text"] == "Write to [EMAIL] today."
    assert result["replacements"] == [
        {"original": "ben@example.com", "placeholder": "[EMAIL]"},
    ]
