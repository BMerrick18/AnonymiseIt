# AnonymiseIt

AnonymiseIt takes pasted text and returns a copy with personal identifiers replaced.

The first version is a privacy-first offline desktop app. Paste text, anonymise it on your own computer, check the result, then copy it.

## How it works

- A Python 3.12 engine finds and replaces identifiers.
- React and TypeScript screens, built with Vite, draw the window.
- Tauri is the Mac and Windows shell.
- Developers create a local `.venv`. Tauri starts that Python engine.
- The window and the engine exchange JSON messages over standard input and output.
- The app runs no local web API.
- The running app makes no network calls and has no telemetry.

Pasted text stays on the machine. The first version keeps no database. Placeholder mappings stay in memory for the current paste only. Pasted text is not written to disk.

## Detection

Rules run first. The ModernBERT NER model then catches names and other identifiers the rules miss.

The first version rules target UK text:

- UK postcodes
- UK phone numbers
- National Insurance numbers
- NHS numbers
- emails
- URLs
- IP addresses
- payment card numbers

The URL rule catches `https://`, `http://`, and `www.` in any letter case, then takes the rest of the non-space token. There is no extra host or TLD check. A match is dropped when nothing remains after that start. Bare domains such as `example.com` stay in the paste.

A URL matches only when the previous character is not an ASCII letter, digit, or underscore, so `notwww.example.com` stays intact. `www.example.com` at the start of the paste, `(www.example.com)`, `,www.example.com`, and `caféwww.example.com` still match.

Trailing cleanup works from the end of the match. Sentence marks and wrapping `>`, `}`, and unmatched `)` or `]` leave the URL. A balanced closer stays in the URL, such as the `)` in `https://en.wikipedia.org/wiki/Python_(programming_language)` and the `]` in `https://[::1]`. A trailing quote leaves the URL only when the matching opening quote sits immediately before it. The replacement original is the cleaned URL text.

The first build runs the identifier model on the CPU.

A paste is limited to 2048 tokens, approximately 7,000 characters. The app counts tokens when you click Anonymise. A paste over the limit is rejected.

If the identifier model is missing, the app still opens, runs the UK rules, and says the identifier model is missing. If the tokenizer is missing, Anonymise stays disabled.

The current model was trained on synthetic UK clinical text. Results on other kinds of pasted text can be weaker.

A clone without `model.onnx` runs the UK rules until the real model file is placed in `models`.

## Playground

Automatic replacements use labelled placeholders such as `[NAME]`, `[POSTCODE]`, `[PHONE]`, and `[EMAIL]`. The same original value gets the same placeholder within one paste.

In the result box you can:

- see redacted spans marked
- highlight missed text and redact it
- restore a redaction to the original words
- switch the display between placeholders and `xxxx`
- copy the style currently shown

Copy stays disabled until you confirm that you have checked the redaction.

## Model files

- The ModernBERT tokenizer ships in this repo at `tokenizer/tokenizer.json`.
- The trained identifier model lives in a local `models` folder and is not stored on GitHub.
- Download the published model into `models` when it is available.
- Apache 2.0 notices for the tokenizer are in `NOTICE`.

## Developer setup

Install these tools once:

- Python 3.12
- Node.js
- Rust
- The Windows or Mac build tools Tauri requires: https://v2.tauri.app/start/prerequisites/

Create the local Python environment from the repository root:

```text
python -m venv .venv
```

The engine requirements include the tokenizer library used to count paste tokens.

On Windows:

```text
.\.venv\Scripts\python.exe -m pip install -r engine\requirements.txt
```

On Mac:

```text
.venv/bin/python -m pip install -r engine/requirements.txt
```

Install the screen libraries:

```text
cd app
npm install
cd ..
```

Start the Tauri app from the repository root. This uses the Tauri CLI installed in `app`:

```text
npm --prefix app exec -- tauri dev
```

The window title is AnonymiseIt. The paste box accepts text. Anonymise stays disabled until the paste box contains some non-whitespace text.

If Python 3.12 is missing or the engine cannot start, the window shows an error and Anonymise stays unavailable. If `tokenizer/tokenizer.json` is missing, the window still opens, Anonymise stays disabled, and the window says the tokenizer is missing. If `models/model.onnx` is missing, the window still opens, Anonymise still runs the UK rules, and the window says the identifier model is missing.

This slice anonymises emails with `[EMAIL]`, UK postcodes with `[POSTCODE]`, UK phone numbers with `[PHONE]`, National Insurance numbers with `[NI_NUMBER]`, NHS numbers with `[NHS_NUMBER]`, URLs with `[URL]`, IP addresses with `[IP]`, and payment card numbers with `[CARD]` when the model is missing. The playground and Copy arrive in later slices. Place `model.onnx` in `models` when you have that file. The `models` folder stays off GitHub.

## Tests

- Python lint: from `engine`, run the `.venv` Python with `-m ruff check .`
- Python: from `engine`, run the `.venv` Python with `-m pytest`
- Screen lint: from `app`, run `npm run lint`
- Screens: from `app`, run `npm test`. These tests cover the window with a fake engine, and the Tauri engine with a mocked `invoke`.
- Typecheck: from `app`, run `npm run typecheck`
- Tauri lint: from `src-tauri`, run `cargo clippy --all-targets -- -D warnings`
- Tauri shell: from `src-tauri`, run `cargo check`

On Windows, the `.venv` Python is `.\.venv\Scripts\python.exe`. On Mac, it is `.venv/bin/python`.

GitHub Actions run Ruff, pytest, ESLint, TypeScript typecheck, Vitest and React Testing Library, Clippy, and `cargo check` on pull requests and on pushes to `main`, on `ubuntu-latest`, without `model.onnx`. The Python job is named `pytest and Ruff`. The screen job is named `ESLint, typecheck, Vitest, and React Testing Library`. The Tauri job is named `cargo check and Clippy`.

## Licence

Apache 2.0. See `LICENSE`.

## Project layout

```text
AnonymiseIt/
  README.md
  LICENSE
  NOTICE
  engine/                 Python anonymiser, rules, NER, placeholders
  app/                    React, TypeScript, and Vite screens
  src-tauri/              Tauri window and local Python engine
  tokenizer/
    tokenizer.json        ModernBERT tokenizer
  models/                 local identifier model, kept off GitHub
```
