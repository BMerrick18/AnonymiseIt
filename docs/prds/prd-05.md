# PRD 05: split the identifier-model ticket

This PRD is the agreed spec for splitting GitHub issue 13 into smaller tickets. Review and edit this file before tickets are published.

The first-build model path in `docs/prds/prd-01.md` stays. This PRD records the overlap rule, model runtime, failed-start path, and ticket split agreed for that work.

`docs/project-notes.md` and `README.md` stay as they are until this PRD is reviewed. After that review, those files will be updated in the later tickets.

## Problem

Issue 13, **Use the identifier model when model.onnx is present**, asks one ticket to load the ONNX model, catch names and the other model labels, merge those spans with the UK rules, add the extra placeholders, apply the combined-stretch overlap rule, and update the README.

That ticket is larger than the earlier UK-rule slices. The repo still has no NER module. `engine/anonymise_it/ner/` has no `labels.json` or `threshold.json`. `onnxruntime` and `numpy` are not in the engine requirements. `detect()` still returns UK-rule spans only.

The combined-stretch overlap rule is also still unbuilt. Today overlapping rule spans drop the loser. `Call 07700 943 476 5919 today.` becomes `Call 07700 [NHS_NUMBER] today.` `192.0.2.0 4111111111111111` becomes `[IP]CARD]`. `192.0.2.10 4111111111111111` becomes `[IP]ARD]11111`.

If issue 13 is built as one ticket, the model path and the overlap rewrite land together, and a review has too much new behaviour to check in one pass.

## Solution

Split issue 13 into four smaller tickets that together deliver the first-build model path.

- Apply the combined-stretch overlap rule, including when `model.onnx` is missing.
- Load the identifier model when `model.onnx` is present, and replace model labels with the matching placeholders.
- If the model file is present but cannot load, keep the engine up, run the UK rules, and tell the window.
- Update `README.md` and `docs/project-notes.md`.

Playground tickets 14 to 17 stay as they are.

## How to build

- After this PRD is reviewed, publish a spec and tickets. Hand one ticket at a time to a new agent.
- Start the later build on a new branch from current `origin/main`.
- Use test-driven development: write the failing test first, then only enough code to pass it.
- Test behaviour through public seams. Python tests use pytest. Screen tests use Vitest and React Testing Library.
- Leave the work uncommitted until review.

## Audience

Developers who clone https://github.com/BMerrick18/AnonymiseIt, run the app locally, and open pull requests.

## Current state

The eight UK rules already run when the model is missing. The window already says `The identifier model is missing.` and still lets Anonymise run. `anonymise()` already accepts a detector, and engine tests already swap in a fake name detector. Placeholder replacement already turns a label such as `NAME` into `[NAME]`. The ModernBERT tokenizer already ships, and it matches the tokenizer beside the trained export.

`models/model.onnx` is absent from this repo. The trained export is on this machine at `C:\Script\AnonymAI-1\models\anonymai-ner\`: `model.onnx`, `labels.json`, `threshold.json`, and `tokenizer.json`. Local development may copy that `model.onnx` into `models`. That file stays off git.

The engine ready message currently reports the model as `present` or `missing` from file existence only. Tauri currently accepts only those two model states.

## Agreed model path

Keep the first-build model contract:

- Rules run first. The model then catches identifiers the rules miss.
- The first build runs the model on the CPU only.
- The decision threshold is `0.95`.
- Uncertain-span highlighting stays out of this build.
- The app does not download the model.
- GPU choice stays out of this build.
- Publishing the model to Hugging Face stays out of this build.

The trained model detects `NAME`, `NHS_NUMBER`, `HOSPITAL_ID`, `NI_NUMBER`, `OTHER_ID`, `DATE`, `AGE_OVER_89`, `PHONE`, `EMAIL`, `URL`, `POSTCODE`, `ADDRESS`, `LOCATION`, `ORGANISATION`, and `OCCUPATION`.

The first version leaves addresses, dates, organisations, locations, occupations, hospital IDs, other IDs, and ages over 89 to the model. IP addresses and payment card numbers stay with the UK rules. The trained model does not detect those two labels.

Add the extra placeholders: `[HOSPITAL_ID]`, `[OTHER_ID]`, `[DATE]`, `[AGE_OVER_89]`, `[ADDRESS]`, `[LOCATION]`, `[ORGANISATION]`, and `[OCCUPATION]`.

The same original value stays an exact, case-sensitive match, including names found by the model. `John` and `john` stay separate.

### Model files

- Ship `engine/anonymise_it/ner/labels.json` from the trained export, including the BIO tag list and `max_length` 2048.
- Ship `engine/anonymise_it/ner/threshold.json` as `{"threshold": 0.95}`.
- Load `models/model.onnx` when it is present. Do not commit that file.
- Pin `onnxruntime==1.32.0` and `numpy==2.6.0` in `engine/requirements.txt`.
- CI installs those packages and still runs without `model.onnx`.

BIO is the tagging style Begin, Inside, Outside. `labels.json` lists tags such as `B-NAME` and `I-NAME`.

### Runtime

Write a small AnonymiseIt NER module. Load the model when the engine starts, if `model.onnx` is present.

A paste is already capped at 2048 tokens, so one model run can cover the whole paste.

A token is part of an identifier when `1 - P(O)` is at least `0.95`. `P(O)` is the model's score that the token is ordinary text. Start a new span when the model marks a token as the beginning of a new identifier. Join neighbouring identifier tokens into one span. Trim leading and trailing spaces from a model span. A joined span takes the identifier label with the strongest total score across its tokens.

Detector spans keep `start`, `end`, `label`, and `text`. Whether a span came from a rule or the model stays inside the merge step.

## Agreed overlap rule

Apply this rule even when `model.onnx` is missing.

- Overlapping spans become one combined stretch covering every shared character. Three or more overlapping spans become one stretch.
- Spans that only touch, with no shared character, stay separate.
- The longer span's label wins.
- When two spans have the same length and one came from a UK rule, the rule wins.
- When two UK-rule spans have the same length, keep today's rule win order, such as an email beating a postcode and an NHS number beating a phone that covers the same digits.
- The replacement original is the combined stretch of paste text.

Agreed examples:

- `Call 07700 943 476 5919 today.` redacts the combined phone and NHS stretch, with the longer span's label.
- `192.0.2.0 4111111111111111` becomes `[CARD]`, because the card span is longer than the IP span.
- A rule span and a model span of the same length keep the rule label.

Ticket 2 merges rule spans and model spans with this same rule.

## Agreed missing and failed model path

If `models/model.onnx` is missing, the app still opens, runs the UK rules, and the window still says `The identifier model is missing.`

If `model.onnx` is present but the model, `labels.json`, `threshold.json`, or `onnxruntime` cannot load:

- the engine still starts
- Anonymise still runs the UK rules
- the window says `The identifier model failed to start. Only the UK rules will run.`

The engine ready message gains a third model state, `failed`. Ticket 3 updates Tauri, the window engine, and the Tauri engine tests so a ready start can carry `model: "failed"`. Today Tauri would treat that state as an engine start error.

Until ticket 3, a failed load may reuse the missing-model message. Ticket 2 still keeps the engine up and runs the UK rules if load fails.

## Tickets

1. Combined-stretch overlap for the UK rules.
2. Load the model and replace model labels. Blocked by ticket 1.
3. Failed model start tells the window. Blocked by ticket 2.
4. Update `README.md` and `docs/project-notes.md`. Blocked by ticket 3.

After this PRD is reviewed, publish those tickets and close issue 13 as superseded.

## Tests

- Ticket 1: detector pytest and engine anonymise pytest.
- Ticket 2: detector pytest with a fake model runner. Engine anonymise pytest still runs without `model.onnx`. Real-model tests skip when that file is absent. The running app never loads the fake runner.
- Ticket 3: pytest for the failed-start ready message, window tests for the failed-start sentence, and Tauri engine tests for `model: "failed"`.
- Ticket 4: docs only.

Keep the existing missing-model window tests. Skip new window tests for model-backed placeholders. The result box already shows the engine text.

GitHub Actions still run without `model.onnx`.

The existing local commands stay, and ticket 2 adds the new Python packages to the engine install:

- From `engine`, run the `.venv` Python with `-m pytest`
- From `engine`, run the `.venv` Python with `-m ruff check .`
- From `app`, run `npm test`
- From `app`, run `npm run typecheck`
- From `app`, run `npm run lint`
- From `src-tauri`, run `cargo clippy --all-targets -- -D warnings`
- From `src-tauri`, run `cargo check`

## Docs

Ticket 4 updates `README.md` and `docs/project-notes.md` so they say:

- the current model was trained on synthetic UK clinical text
- a clone without `model.onnx` runs the UK rules until the real model file is placed in `models`
- a present model that fails to start still runs the UK rules
- the extra model placeholders

Leave `NOTICE` as it is for this work. Developers install `onnxruntime` and `numpy` with pip. The later installer can add bundled-library notices.

## Out of scope

- Playground restore, redact, edit, style switch, and Copy confirmation
- Uncertain-span highlighting
- GPU choice
- Publishing the model to Hugging Face
- Downloading the model from the app
- Chunking pastes over 2048 tokens
- Country packs beyond the UK
- Changing `NOTICE` in this work
- Updating `docs/project-notes.md` and `README.md` before this PRD is reviewed

## Done

This split is done when:

1. Issue 13 has been replaced by the four tickets in this PRD.
2. Combined-stretch overlap works for the UK rules, including when `model.onnx` is missing.
3. With `model.onnx` present and loadable, a model label such as a name is replaced with the matching placeholder.
4. Overlapping spans follow the longer-label rule, with a rule winning on equal length.
5. With `model.onnx` missing, rules still run and the window says the identifier model is missing.
6. With `model.onnx` present but unloadable, the engine still starts, the UK rules still run, and the window says the identifier model failed to start.
7. `labels.json` and `threshold.json` ship in the repo. `model.onnx` does not.
8. `README.md` and `docs/project-notes.md` match this PRD.
9. The named pytest, Vitest, Tauri, Ruff, ESLint, typecheck, Clippy, and `cargo check` commands pass.

## After approval

1. Publish a spec and tickets from this PRD.
2. Hand one ticket at a time to a new agent.
3. Start the later build on a new branch from current `origin/main`.
4. Leave the work uncommitted.
