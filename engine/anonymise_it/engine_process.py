import json
import sys

from anonymise_it.anonymise import anonymise
from anonymise_it.start import start_status

ANONYMISE_TYPE = "anonymise"
ERROR_TYPE = "error"
INVALID_JSON_MESSAGE = "The engine request was not JSON."
UNKNOWN_REQUEST_MESSAGE = "The engine request was not an anonymise request."


# Reads and writes JSON as UTF-8, including when Windows pipes would use another encoding.
def configure_stdio() -> None:
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")


EngineMessage = dict[str, str | int | list[dict[str, str]]]


# Writes one JSON object as a single stdout line so the window can read it.
def write_message(message: EngineMessage) -> None:
    print(json.dumps(message), flush=True)


# Tells the window that the engine process has started, and whether the tokenizer and model are present.
def write_ready() -> None:
    write_message(start_status())


# Builds one engine error reply with a short English message.
def error_reply(message: str) -> dict[str, str]:
    return {"type": ERROR_TYPE, "message": message}


# Turns one stdin JSON line into an anonymise result, an error reply, or nothing.
def handle_request_line(line: str) -> EngineMessage | None:
    stripped = line.strip()
    if stripped == "":
        return None
    try:
        request = json.loads(stripped)
    except json.JSONDecodeError:
        return error_reply(INVALID_JSON_MESSAGE)
    if not isinstance(request, dict) or request.get("type") != ANONYMISE_TYPE:
        return error_reply(UNKNOWN_REQUEST_MESSAGE)
    paste = request.get("text", "")
    if not isinstance(paste, str):
        paste = ""
    return anonymise(paste)


# Reads anonymise requests until the window closes the engine input.
def serve_requests() -> None:
    for line in sys.stdin:
        result = handle_request_line(line)
        if result is not None:
            write_message(result)


# Starts the engine: announce ready, then answer anonymise requests until stdin closes.
def run_engine_process() -> None:
    configure_stdio()
    write_ready()
    serve_requests()
