import json
import sys

from anonymise_it.start import start_status


# Reads and writes JSON as UTF-8, including when Windows pipes would use another encoding.
def configure_stdio() -> None:
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")


# Writes one JSON object as a single stdout line so the window can read it.
def write_message(message: dict[str, str]) -> None:
    print(json.dumps(message), flush=True)


# Tells the window that the engine process has started, and whether the tokenizer is present.
def write_ready() -> None:
    write_message(start_status())


# Waits until the window closes the engine input, then stops.
def wait_until_input_closes() -> None:
    for _line in sys.stdin:
        continue


# Starts the engine: announce ready, then stay alive until stdin closes.
def run_engine_process() -> None:
    configure_stdio()
    write_ready()
    wait_until_input_closes()
