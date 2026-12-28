# AnonymiseIt

AnonymiseIt takes pasted text and returns a copy with personal identifiers replaced.

The first version is a privacy-first offline desktop app. People paste text, anonymise it on their own computer, check the result, then copy it.

## Audience

- First audience: developers who clone the public GitHub repo and run the app locally.
- Later audience: anyone who downloads a Mac or Windows app and uses it offline.

GitHub repo: https://github.com/BMerrick18/AnonymiseIt  
The GitHub repo is public.

## Architecture

The long-run shape is an offline desktop app:

- Python 3.12 engine finds and replaces identifiers.
- React and TypeScript screens, built with Vite, draw the window.
- Tauri is the Mac and Windows shell.
- Tauri starts the Python engine as a sidecar.
- The window and the engine exchange JSON messages over standard input and output.
- The installed app runs no local web API.
- The running app makes no network calls and has no telemetry.

This leaves the default FastAPI and Next.js stack. The reason is the end goal: a privacy-first downloadable offline app.

The first GitHub version is already this Tauri desktop app.

## Detection

Rules run first and catch as much as they can. The ModernBERT NER model then catches names and other identifiers the rules miss.

First version rules target UK text:

- UK postcodes
- UK phone numbers
- National Insurance numbers
- NHS numbers
- emails
- URLs
- IP addresses
- payment card numbers

Country-specific rules live in separate packs so later countries can be added beside the UK pack.

The first build runs the name model on the CPU only. GPU support is a later choice.

A paste must fit in one run of the trained model. That limit is 2048 tokens, including the two special tokens the model adds, so the paste itself may use 2046 tokens. The app counts tokens with the ModernBERT tokenizer when the user clicks Anonymise. The same cap applies when the name model is missing and only the UK rules run. The app does not split a paste into chunks. A paste over the limit is not accepted. The window does not count tokens or show a too-long warning while the user types or pastes.

The token limit lives in one file: `engine/anonymise_it/paste_limit.py`. Future edits change the cap there. That file also holds the approximate character count shown beside the token limit: 7,000 characters.

If `model.onnx` is missing from `models`, the app still opens, runs the UK rules, and tells the user the name model is missing. It does not download the model on its own. The paste cap still runs, because the tokenizer ships in the repo.

If `tokenizer/tokenizer.json` is missing, the app still opens, keeps Anonymise disabled, and tells the user the tokenizer is missing.

## Replacement and playground

Automatic replacements use labelled placeholders, such as `[NAME]`, `[POSTCODE]`, and `[EMAIL]`. The same original value gets the same placeholder within one paste.

Placeholder labels follow the identifier type: `[NAME]`, `[POSTCODE]`, `[PHONE]`, `[NI_NUMBER]`, `[NHS_NUMBER]`, `[EMAIL]`, `[URL]`, `[IP]`, `[CARD]`, `[REDACTED]`.

The result box is a playground:

- Redacted spans are visually marked.
- The user can highlight missed text and redact it as `[REDACTED]`.
- The user can select a redaction and restore the original words.
- Manual redact asks: redact only this instance, or redact all instances of this text.
- Unredact asks: restore only this instance, or restore all instances of that original text.
- The playground starts in placeholder style.
- The user can switch the display to `xxxx` for every redaction.
- Copy copies the style currently shown.

Copy stays disabled until the user ticks a box confirming they have checked the redaction. Any later playground change clears that tick and disables Copy again.

## Data

The first version keeps no database. The placeholder mapping stays in memory for the current paste only. Pasted text is not written to disk.

## Tokenizer and model files

- The ModernBERT tokenizer ships in the GitHub repo at `tokenizer/tokenizer.json`.
- The paste cap reads that file. A clone can count tokens with no extra download.
- If that tokenizer file is missing, Anonymise stays disabled and the window says the tokenizer is missing.
- The trained ModernBERT name model lives in a local `models` folder.
- That `models` folder stays off GitHub.
- The model will be published as a public Hugging Face repo.
- Download the model into `models` after that repo exists. The Hugging Face repo name can be chosen when the account is created.
- A free Hugging Face account is enough for that public repo. The project owner does not have an account yet; that is a later human step.
- The later Mac and Windows installer will bundle the tokenizer and the model so the download works offline.
- The repo keeps the Apache 2.0 notices for the shipped ModernBERT tokenizer. See `NOTICE`.

The name model is not published yet. Until it is, a clone can still use the tokenizer and, once the engine exists, the UK rules.

## Window

The first version window has:

- a paste box
- an Anonymise button
- a playground result box
- a style switch between placeholders and `xxxx`
- a confirmation tick box
- a Copy button

The window shows the limit as 2048 tokens, approximately 7,000 characters, for people who do not know what a token is. Token counting runs when the user clicks Anonymise. If the paste is over 2048 tokens, the window shows an alert that the paste is too long, and it does not anonymise. The alert tells the user how many tokens their paste was, and what the limit is, so they can see how far over they are. No warning appears while the user types or pastes.

## Tests

- Python tests: pytest
- Screen tests: Vitest and React Testing Library

## Licence

Apache 2.0. See `LICENSE`.

The fine-tuned model still needs a licence that can be given, based on the training data. The repo and the later installer must ship the required notices for the Apache 2.0 ModernBERT tokenizer, and for any bundled Apache 2.0 model files.

## Developer setup

GitHub developers need one-time machine tools:

- Python 3.12
- Node.js
- Rust
- The Windows or Mac build tools Tauri requires: https://v2.tauri.app/start/prerequisites/

Project libraries go in requirement files:

- Python packages in the engine requirements
- JavaScript packages in `app/package.json`, installed with npm
- Rust crates in `src-tauri/Cargo.toml`

Those requirement files and their install commands land with the first build. Until then, clone the repo and keep `tokenizer/tokenizer.json` in place.

## Folder structure

```text
AnonymiseIt/
  README.md
  LICENSE
  NOTICE                  Apache 2.0 notices for the shipped ModernBERT tokenizer
  engine/                 Python anonymiser, rules, NER, placeholders
    anonymise_it/
      paste_limit.py      the 2048-token paste cap and the approximate 7,000-character count
      countries/
        uk/               UK rules; later countries sit beside this
      ner/
      replace/
    tests/
  app/                    React, TypeScript, and Vite screens
  src-tauri/              Tauri window and Python sidecar
  tokenizer/
    tokenizer.json        ModernBERT tokenizer, shipped in the GitHub repo
  models/                 local ModernBERT name model, kept off GitHub
```

## Later, not in the first build

- Mac and Windows downloadable installers
- GPU choice, including a larger Windows GPU build if needed
- Country packs beyond the UK
- Another downloadable small language model, if wanted later

## Agreed defaults

- A paste is capped at 2048 tokens, counted with the ModernBERT tokenizer. The cap applies with or without the name model. Oversized pastes are rejected. The app does not chunk long pastes. The limit is set in `engine/anonymise_it/paste_limit.py`. The tokenizer ships in the repo at `tokenizer/tokenizer.json`. The window shows the limit as 2048 tokens, approximately 7,000 characters. Token counting runs when the user clicks Anonymise. If the paste is too long, the alert shows how many tokens the paste was and what the limit is. No warning appears while the user types or pastes.
- Placeholder labels follow the identifier type: `[NAME]`, `[POSTCODE]`, `[PHONE]`, `[NI_NUMBER]`, `[NHS_NUMBER]`, `[EMAIL]`, `[URL]`, `[IP]`, `[CARD]`, `[REDACTED]`.
- The Hugging Face model repo name can be chosen when the account is created.
