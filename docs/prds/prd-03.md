# PRD 03: harden the paste-limit engine path

This PRD is the agreed hardening spec for the uncommitted issue 4 work. Review and edit this file before tickets are published.

The paste-limit behaviour in `docs/prds/prd-01.md`, `docs/project-notes.md`, and GitHub issue 4 stays as it is. This PRD covers the Standards findings from the issue 4 review.

`docs/project-notes.md` and `README.md` stay as they are unless this review changes a product rule.

## Problem

Issue 4 rejects a paste over 2048 tokens. The review found no paste-limit spec misses. It found six Standards findings on the new engine path:

- Two Anonymise clicks can mix engine replies.
- `anonymisePaste` has no failure path, so a thrown engine error shows nothing.
- Any reply that is not a complete `too_long` is treated as `within_limit`.
- Invalid JSON kills the engine process.
- The window hardcodes `2048` and `7,000`.
- `modernbert_tokenizer()` has no return type.

If this path is committed as it is, a mixed reply can show the wrong token count, a broken reply can be accepted as a short paste, and one bad stdin line can kill the engine.

## Solution

Harden the paste-limit engine path on `feature/issue4-paste-limit` before that branch is committed.

- Keep one engine conversation at a time.
- Treat only a complete `too_long` reply or a `within_limit` reply as success.
- Keep the engine alive on a bad stdin line, and always write a reply that Tauri can read.
- Leave the visible failed-run alert and the working-state UI to issue 5.
- Keep the hardcoded window sentence for the paste limit.

## How to build

- Do this work on `feature/issue4-paste-limit`, on top of the current uncommitted issue 4 changes.
- Use test-driven development: write the failing test first, then only enough code to pass it.
- Test behaviour through public seams. Python tests use pytest. Screen tests use Vitest and React Testing Library.
- After this PRD is reviewed, publish a spec and tickets. Hand one ticket at a time to a new agent.
- Leave the work uncommitted until review.

## Audience

Developers who clone https://github.com/BMerrick18/AnonymiseIt, run the app locally, and open pull requests.

## Current state

The issue 4 work is uncommitted on `feature/issue4-paste-limit`.

The paste-limit path already:

- counts tokens with the ModernBERT tokenizer when the user clicks Anonymise
- allows 2048 tokens and rejects 2049 tokens, including the two special tokens
- shows `2048 tokens, approximately 7,000 characters`
- shows a too-long alert with the paste token count and the limit
- shows no warning while the user types or pastes

Issue 5, **Anonymise emails when the model is missing**, already owns:

- showing that the window is working while Anonymise is running
- keeping Anonymise disabled until that run finishes
- showing an error if the engine fails during a run, leaving the paste, and keeping Copy disabled

## Agreed fixes

### One conversation at a time

Tauri adds one conversation lock around the whole anonymise write-then-read.

The existing stdin lock and stdout lock stay.

The next anonymise call waits until the current write-then-read has finished.

Disabling Anonymise while a run is in progress stays in issue 5.

### Success replies

The window accepts only these engine replies as success:

- `too_long`, with numeric `token_count` and numeric `token_limit`
- `within_limit`

Every other engine reply is a failure. A failed reply is never treated as a short paste.

### Failed result

The window engine interface gains a third anonymise result:

```ts
{ status: "failed"; message: string }
```

A Tauri invoke failure during Anonymise becomes this `failed` result. The Tauri engine does not throw that failure to the window.

The `message` is kept on the result so issue 5 can show it later.

### Window behaviour until issue 5

On a failed Anonymise click, the window:

- leaves the paste as it is
- leaves the result box empty
- leaves any existing too-long alert as it is
- shows no new error text

If `engine.anonymise` throws, the window catches that throw and does the same.

Issue 5 will add the visible failed-run alert.

### Bad stdin lines

The engine process stays alive when a stdin line is invalid JSON.

The engine process stays alive when a stdin line is valid JSON but is not an anonymise request.

In both cases the engine writes one reply:

```json
{ "type": "error", "message": "..." }
```

The message is a short English sentence. Suggested wording:

- invalid JSON: `The engine request was not JSON.`
- unknown request: `The engine request was not an anonymise request.`

An empty stdin line can stay ignored, with no reply. Tauri sends a JSON line.

A non-string `text` field stays coerced to an empty paste. Tauri always sends a string.

### Window limit sentence

The window keeps the hardcoded sentence `2048 tokens, approximately 7,000 characters`.

`engine/anonymise_it/paste_limit.py` still holds `TOKEN_LIMIT` and `APPROXIMATE_CHARACTER_COUNT`.

This PRD does not add a protocol message that sends those numbers to the window.

### Test helper type

`modernbert_tokenizer()` in `engine/tests/test_paste_limit.py` gets a return type.

## Tests

Keep the existing paste-limit pytest and Vitest checks.

Add:

- pytest: an invalid JSON line gets an `error` reply, and the engine still answers the next anonymise request
- pytest: a JSON line that is not an anonymise request gets an `error` reply, and the engine still answers the next anonymise request
- Vitest and React Testing Library: a `failed` engine result is not treated as a short paste. The paste stays, the result box stays empty, and any existing too-long alert stays as it is

Engine tests still run without `model.onnx`.

Screen tests still talk to a fake engine.

Later decision: Tauri engine tests also mock `invoke` and call `createTauriEngine()`. Window tests still use a fake engine. The Tauri tests check that only a complete `too_long` reply or a `within_limit` reply counts as success, and that an invoke failure becomes a `failed` result.

The existing local commands stay:

- From `engine`, run the `.venv` Python with `-m pytest`
- From `engine`, run the `.venv` Python with `-m ruff check .`
- From `app`, run `npm test`
- From `app`, run `npm run typecheck`
- From `app`, run `npm run lint`
- From `src-tauri`, run `cargo clippy --all-targets -- -D warnings`
- From `src-tauri`, run `cargo check`

## Out of scope

- Changing the 2048-token paste-limit rule
- Detection and replacement
- Playground and Copy
- Working-state UI while Anonymise is running
- The visible failed-run alert
- Sending the token limit or the approximate character count from Python to the window
- Handling a tokenizer that disappears after start
- Counting tokens on the Vite page outside Tauri
- Changing the Vite stub that returns `within_limit` outside Tauri
- A new Rust unit test for overlapping Anonymise clicks

## Done

This change is done when:

1. Two Anonymise clicks cannot mix engine replies.
2. Only a complete `too_long` reply or a `within_limit` reply counts as success.
3. A bad stdin line writes an `error` reply, and the engine still answers the next paste.
4. A failed Anonymise click is not treated as a short paste.
5. Until issue 5, a failed click leaves the paste, the empty result box, and any existing too-long alert as they are.
6. The window still shows `2048 tokens, approximately 7,000 characters`.
7. `modernbert_tokenizer()` has a return type.
8. The new pytest and Vitest checks pass, and the existing local test and lint commands pass.

## After approval

1. Publish a spec and tickets from this PRD.
2. Hand one ticket at a time to a new agent.
3. Build on `feature/issue4-paste-limit`.
4. Leave the work uncommitted.
