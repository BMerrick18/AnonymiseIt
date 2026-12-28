# AnonymiseIt

AnonymiseIt takes pasted text and returns a copy with personal identifiers replaced.

The first version is a privacy-first offline desktop app. Paste text, anonymise it on your own computer, check the result, then copy it.

## How it works

- A Python 3.12 engine finds and replaces identifiers.
- React and TypeScript screens, built with Vite, draw the window.
- Tauri is the Mac and Windows shell.
- Tauri starts the Python engine as a sidecar.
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

The first build runs the name model on the CPU.

A paste is limited to 2048 tokens, approximately 7,000 characters. The app counts tokens when you click Anonymise. A paste over the limit is rejected.

If the name model is missing, the app still opens, runs the UK rules, and says the name model is missing. If the tokenizer is missing, Anonymise stays disabled.

## Playground

Automatic replacements use labelled placeholders such as `[NAME]`, `[POSTCODE]`, and `[EMAIL]`. The same original value gets the same placeholder within one paste.

In the result box you can:

- see redacted spans marked
- highlight missed text and redact it
- restore a redaction to the original words
- switch the display between placeholders and `xxxx`
- copy the style currently shown

Copy stays disabled until you confirm that you have checked the redaction.

## Model files

- The ModernBERT tokenizer ships in this repo at `tokenizer/tokenizer.json`.
- The trained name model lives in a local `models` folder and is not stored on GitHub.
- Download the published model into `models` when it is available.
- Apache 2.0 notices for the tokenizer are in `NOTICE`.

## Developer setup

Install these tools once:

- Python 3.12
- Node.js
- Rust
- The Windows or Mac build tools Tauri requires: https://v2.tauri.app/start/prerequisites/

Project libraries:

- Python packages in the engine requirements
- JavaScript packages in `app/package.json`, installed with npm
- Rust crates in `src-tauri/Cargo.toml`

## Tests

- Python: pytest
- Screens: Vitest and React Testing Library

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
  src-tauri/              Tauri window and Python sidecar
  tokenizer/
    tokenizer.json        ModernBERT tokenizer
  models/                 local name model, kept off GitHub
```
