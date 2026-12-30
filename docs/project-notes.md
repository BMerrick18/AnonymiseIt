# AnonymiseIt

AnonymiseIt takes pasted text and returns a copy with personal identifiers replaced.

The first version is a privacy-first offline desktop app. People paste text, anonymise it on their own computer, check the result, then copy it.

The reviewed first-build spec is `docs/prds/prd-01.md`. These notes match that PRD. Read this file before changing the app, the repo shape, or the agreed defaults.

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
- Developers create a local `.venv`. Tauri starts that Python engine.
- The window and the engine exchange JSON messages over standard input and output.
- The engine ready line is `{"type":"ready","tokenizer":"present"|"missing","model":"present"|"missing"}`.
- An anonymise request is `{"type":"anonymise","text":"..."}`.
- A successful anonymise reply is `{"type":"anonymised","text":"...","replacements":[{"original":"...","placeholder":"[EMAIL]"}]}`.
- A too-long reply stays `{"type":"too_long","token_count":...,"token_limit":2048}`.
- The installed app runs no local web API.
- The running app makes no network calls and has no telemetry.
- A bundled sidecar waits for the later Mac and Windows installer.

This leaves the default FastAPI and Next.js stack. The reason is the end goal: a privacy-first downloadable offline app.

The first GitHub version is already this Tauri desktop app.

## Detection

Rules run first. The ModernBERT model then catches identifiers the rules miss.

First version UK rules:

- UK postcodes
- UK phone numbers
- National Insurance numbers
- NHS numbers
- emails
- URLs
- IP addresses
- payment card numbers

Country-specific rules live in separate packs so later countries can sit beside the UK pack.

The trained model detects:

- `NAME`
- `NHS_NUMBER`
- `HOSPITAL_ID`
- `NI_NUMBER`
- `OTHER_ID`
- `DATE`
- `AGE_OVER_89`
- `PHONE`
- `EMAIL`
- `URL`
- `POSTCODE`
- `ADDRESS`
- `LOCATION`
- `ORGANISATION`
- `OCCUPATION`

The first version leaves addresses, dates, organisations, locations, occupations, hospital IDs, other IDs, and ages over 89 to the model. The eight UK rules stay on the structured values they can catch reliably.

The URL rule catches `https://`, `http://`, and `www.` in any letter case. After that start, it takes the rest of the non-space token. There is no extra host or TLD check. `https://localhost` and `www.example` still count. A match is dropped when nothing remains after `https://`, `http://`, or `www.`. Bare domains such as `example.com` stay in the paste. `ftp://`, `file://`, `ssh://`, `mailto:`, and other schemes stay out of this version.

A URL matches only when the previous character is not an ASCII letter, digit, or underscore. `notwww.example.com`, `prefixhttps://example.com/notes`, and `prefix_https://example.com/notes` stay intact. `www.example.com` at the start of the paste, `(www.example.com)`, `,www.example.com`, and `caféwww.example.com` still match.

Trailing cleanup works from the end of the match until no strippable character remains. `.`, `,`, `;`, `:`, `!`, `?`, `>`, and `}` leave the URL. A trailing `)` stays in the URL when it closes a `(` that is still open inside that URL; otherwise it is stripped. The same rule applies to `]` and `[`. A trailing quote is stripped only when the matching opening quote is the character immediately before the URL. The pairs are `"`, `'`, `“` with `”`, and `‘` with `’`. A mismatched closer stays in the URL. A space between the opening quote and the URL means the later quote is not treated as wrapping. The replacement original is the cleaned URL text.

The first build runs the model on the CPU only. The decision threshold is `0.95`. Uncertain-span highlighting is out of this build.

When spans overlap, the app redacts the combined stretch of text. The longer span’s label wins. A rule wins only when the two spans are the same length.

The current model was trained on synthetic UK clinical text. Results on other kinds of pasted text can be weaker. The README must say that.

## Paste limit

A paste must fit in one run of the trained model. The limit is 2048 tokens, including the two special tokens the model adds, so the paste itself may use 2046 tokens.

- The engine counts tokens with the ModernBERT tokenizer when the user clicks Anonymise.
- The same cap applies when the model is missing and only the UK rules run.
- The app does not split a paste into chunks.
- A paste over the limit is not accepted.
- The window shows the limit as 2048 tokens, approximately 7,000 characters.
- Token counting runs when the user clicks Anonymise.
- If the paste is too long, the window shows an alert with the paste token count and the limit, and it does not anonymise.
- No warning appears while the user types or pastes.
- The token limit lives in `engine/anonymise_it/paste_limit.py`. That file also holds the approximate 7,000-character count.

## Tokenizer and model files

- The ModernBERT tokenizer ships in the GitHub repo at `tokenizer/tokenizer.json`.
- `engine/anonymise_it/ner/labels.json` and `engine/anonymise_it/ner/threshold.json` ship in the GitHub repo.
- The trained model file is `models/model.onnx`. That `models` folder stays off GitHub.
- A GitHub clone needs only `model.onnx` from Hugging Face, once that public repo exists.
- Until then, local development may copy `model.onnx` from the local trained export into `models`. That file stays off git.
- The app does not download the model on its own.
- If `model.onnx` is missing, the app still opens, runs the UK rules, and says the identifier model is missing.
- If `tokenizer/tokenizer.json` is missing, the app still opens, keeps Anonymise disabled, and says the tokenizer is missing.
- The later Mac and Windows installer will bundle the tokenizer and the model.
- The repo keeps the Apache 2.0 notices for the shipped ModernBERT tokenizer. See `NOTICE`.
- The Hugging Face repo name can be chosen when the account is created. The project owner does not have an account yet.

## Replacement

Automatic replacements use labelled placeholders. The same original value gets the same placeholder within one paste. “The same original value” means an exact, case-sensitive match, so `John` and `john` stay separate.

Placeholder labels:

- `[NAME]`
- `[POSTCODE]`
- `[PHONE]`
- `[NI_NUMBER]`
- `[NHS_NUMBER]`
- `[EMAIL]`
- `[URL]`
- `[IP]`
- `[CARD]`
- `[HOSPITAL_ID]`
- `[OTHER_ID]`
- `[DATE]`
- `[AGE_OVER_89]`
- `[ADDRESS]`
- `[LOCATION]`
- `[ORGANISATION]`
- `[OCCUPATION]`
- `[REDACTED]`

Anonymise returns the cleaned text plus the replacement list. The window keeps that mapping in memory for Restore until the paste changes or Anonymise runs again.

## Playground

The result box is an editable playground. The user is accountable for typed changes.

- Redacted spans are highlighted in both placeholder style and `xxxx` style.
- Each intact redaction is clickable. A click offers restore only this instance, or restore all instances of that original text.
- The user highlights missed plain text and chooses redact only this instance, or redact all instances of this text. Manual redaction uses `[REDACTED]`.
- Manual “redact all instances” uses the same exact, case-sensitive match as automatic replacement.
- A mixed highlight, a partial placeholder, or a highlight across a redaction leaves the text unchanged and asks the user to highlight only plain text.
- Restore works only while the original placeholder text is still intact.
- After edits, intact placeholders are matched from left to right against the remaining redaction list.
- A typed placeholder that the app never produced, such as a typed `[NAME]`, is ordinary text.
- The playground starts in placeholder style.
- The user can switch the display to `xxxx` for every intact redaction.
- After an edit, the style switch rewrites only intact placeholders, and manual redact still works on highlighted plain text.
- Typing or editing clears only the confirmation tick and turns Copy off. Other marks and Restore stay as they are.
- Copy copies the style currently shown.
- Copy stays disabled until the user ticks a box confirming they have checked the redaction.
- Any later playground change, including typing and a new Anonymise result, clears that tick and disables Copy again.
- If the user edits the paste box after a result is showing, the playground, the confirmation tick, and Copy all reset.
- If the user clicks Anonymise again, the playground is replaced with a fresh result from the paste box.

## Window

The window title is AnonymiseIt.

The first version window has:

- a paste box
- an Anonymise button
- a playground result box
- a style switch between placeholders and `xxxx`
- a confirmation tick box that says the user has checked the redaction
- a Copy button

Anonymise stays disabled until the paste box contains some non-whitespace text.

While Anonymise is running, the window shows that it is working, and Anonymise stays disabled until that run finishes.

If Python 3.12 is missing or the engine cannot start, the window shows an error and Anonymise stays unavailable.

If the engine fails during a run, the window shows an error, leaves the paste as it is, and keeps Copy disabled.

## Data

The first version keeps no database. The placeholder mapping stays in memory for the current paste only. Pasted text is not written to disk.

## Tests

- Python tests: pytest
- Python lint: Ruff. From `engine`, run the `.venv` Python with `-m ruff check .`
- Screen lint: ESLint. From `app`, run `npm run lint`
- Screen tests: Vitest and React Testing Library
- Window tests talk to a fake engine.
- Tauri engine tests mock `invoke` and call `createTauriEngine()`. They check that only a complete `too_long` reply or a complete `anonymised` reply counts as success, and that an invoke failure becomes a `failed` result. This extra seam was agreed after the issue 28 review.
- Tauri lint: Clippy. From `src-tauri`, run `cargo clippy --all-targets -- -D warnings`
- Pytest uses a small fake detector. The running app never loads that fake detector.
- Engine tests run without `model.onnx`.
- GitHub Actions run Ruff, pytest, ESLint, TypeScript typecheck, Vitest and React Testing Library, Clippy, and `cargo check` on pull requests and on pushes to `main`, on `ubuntu-latest`, without `model.onnx`. The Python job is named `pytest and Ruff`. The screen job is named `ESLint, typecheck, Vitest, and React Testing Library`. The Tauri job is named `cargo check and Clippy`.
- The README says a clone without `model.onnx` runs the UK rules until the real model file is placed in `models`.

## Developer setup

GitHub developers need one-time machine tools:

- Python 3.12
- Node.js
- Rust
- The Windows or Mac build tools Tauri requires: https://v2.tauri.app/start/prerequisites/

Project libraries:

- Python packages in the engine requirements, installed into a local `.venv`
- JavaScript packages in `app/package.json`, installed with npm
- Rust crates in `src-tauri/Cargo.toml`

The first-build README tells a developer how to install those libraries, place `model.onnx` in `models`, and start the Tauri app.

## Folder structure

```text
AnonymiseIt/
  README.md
  LICENSE
  NOTICE
  docs/
    project-notes.md
    prds/
      prd-01.md
  engine/
    anonymise_it/
      paste_limit.py
      countries/
        uk/
      ner/
        labels.json
        threshold.json
      replace/
    tests/
  app/
  src-tauri/
  tokenizer/
    tokenizer.json
  models/
    model.onnx
```

## Out of scope for this version

- Mac and Windows downloadable installers
- A bundled Python sidecar
- GPU choice
- Country packs beyond the UK
- Another downloadable small language model
- Publishing the model to Hugging Face
- Uncertain-span highlighting
- Chunking pastes over 2048 tokens

## Done

The first version is done when a developer can:

1. Clone the repo.
2. Install the project libraries and start the Tauri app.
3. Paste UK text and anonymise it with the rules.
4. Use the model when `model.onnx` is in `models`.
5. Review, click, highlight, restore, redact, edit, and switch style in the playground.
6. Copy only after confirming the check.

## Licence

Apache 2.0. See `LICENSE`.

The fine-tuned model still needs a licence that can be given, based on the training data. The repo and the later installer must ship the required notices for the Apache 2.0 ModernBERT tokenizer, and for any bundled Apache 2.0 model files.

## Agreed defaults

- A paste is capped at 2048 tokens, counted with the ModernBERT tokenizer. The cap applies with or without the identifier model. Oversized pastes are rejected. The app does not chunk long pastes. The limit is set in `engine/anonymise_it/paste_limit.py`. The tokenizer ships in the repo at `tokenizer/tokenizer.json`. The window shows the limit as 2048 tokens, approximately 7,000 characters. Token counting runs when the user clicks Anonymise. If the paste is too long, the alert shows how many tokens the paste was and what the limit is. No warning appears while the user types or pastes.
- The URL rule catches `https://`, `http://`, and `www.` in any letter case, then takes the rest of the non-space token. A URL matches only when the previous character is not an ASCII letter, digit, or underscore. Trailing cleanup leaves wrapping marks and sentence punctuation in the paste, and keeps a balanced closer in the URL.
- Placeholder labels follow the identifier type, including the extra trained labels and `[REDACTED]`. The same original value is an exact, case-sensitive match.
- The identifier model decision threshold is `0.95`. Uncertain-span highlighting is out of this build.
- The Hugging Face model repo name can be chosen when the account is created.
