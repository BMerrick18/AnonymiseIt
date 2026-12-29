import json
import subprocess
import sys
import threading

from test_engine_start import ENGINE_ROOT

REPLY_TIMEOUT_SECONDS = 2


# Starts the engine process and returns the running process with piped streams.
def start_engine_process() -> subprocess.Popen[str]:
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
    return process


# Reads one stdout line, or fails if the engine writes nothing in time.
def read_engine_line(process: subprocess.Popen[str]) -> str:
    assert process.stdout is not None
    lines: list[str] = []

    # Reads the next engine stdout line on a worker thread.
    def read_line() -> None:
        lines.append(process.stdout.readline())

    reader = threading.Thread(target=read_line)
    reader.start()
    reader.join(REPLY_TIMEOUT_SECONDS)
    assert not reader.is_alive(), "the engine wrote no reply"
    assert lines, "the engine wrote no reply"
    return lines[0]


# Writes one stdin line and returns the next JSON reply from the engine.
def read_engine_reply(
    process: subprocess.Popen[str],
    line: str,
) -> dict[str, str | int | list[dict[str, str]]]:
    assert process.stdin is not None
    process.stdin.write(line + "\n")
    process.stdin.flush()
    return json.loads(read_engine_line(process))


# Closes the engine input and waits for the process to exit.
def stop_engine_process(process: subprocess.Popen[str]) -> None:
    assert process.stdin is not None
    process.stdin.close()
    process.wait(timeout=5)


# Checks that invalid JSON writes an error reply and the engine still answers the next paste.
def test_invalid_json_line_writes_error_and_engine_still_answers() -> None:
    process = start_engine_process()
    try:
        error_reply = read_engine_reply(process, "this is not json")
        next_reply = read_engine_reply(
            process,
            json.dumps({"type": "anonymise", "text": "Patient lives in Leeds."}),
        )
    finally:
        stop_engine_process(process)

    assert error_reply == {
        "type": "error",
        "message": "The engine request was not JSON.",
    }
    assert next_reply["type"] == "anonymised"


# Checks that a JSON line that is not an anonymise request writes an error reply and the engine still answers.
def test_unknown_request_writes_error_and_engine_still_answers() -> None:
    process = start_engine_process()
    try:
        error_reply = read_engine_reply(process, json.dumps({"type": "status"}))
        next_reply = read_engine_reply(
            process,
            json.dumps({"type": "anonymise", "text": "Patient lives in Leeds."}),
        )
    finally:
        stop_engine_process(process)

    assert error_reply == {
        "type": "error",
        "message": "The engine request was not an anonymise request.",
    }
    assert next_reply["type"] == "anonymised"
