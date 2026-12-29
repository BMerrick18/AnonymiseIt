# PRD 02: linters and GitHub CI

This PRD is the agreed lint spec. Review and edit this file before tickets are published.

`docs/project-notes.md` and `README.md` stay as they are until this PRD is reviewed. After that review, those files will be updated to match this file.

## Problem

The repo has tests, TypeScript typecheck, and a Tauri compile check. It has no linters. A lint problem can land on `main` unless a person notices it. Developers also have no shared local lint commands.

## Solution

Add one linter for each language in the project, and run those same checks in GitHub CI:

- Python: Ruff
- TypeScript: ESLint
- Rust: Clippy

A lint finding fails the local command and fails CI. CI runs the same checks a developer can run on their machine.

## How to build

- Add the linters, config, local commands, and CI steps.
- Fix current lint findings so CI starts green.
- Run the same lint commands locally.
- After this PRD is reviewed, publish a spec and tickets. Hand one ticket at a time to a new agent.
- Leave the work uncommitted until review. GitHub will not run the new lint steps until the change is committed and pushed.

## Audience

Developers who clone https://github.com/BMerrick18/AnonymiseIt, run the app locally, and open pull requests.

## Current CI

The CI file is `.github/workflows/tests.yml`.

It starts on pull requests and on pushes to `main`. It runs three jobs on `ubuntu-latest`, with read-only `contents` permission, and without `model.onnx`:

- pytest in `engine`
- TypeScript typecheck, Vitest, and React Testing Library in `app`
- `cargo check` in `src-tauri`

Leave the setup files alone:

- `.github/workflows/needs-triage.yml`
- `.github/workflows/skill-frontmatter.yml`

## Agreed linters

### Python: Ruff

- Pin Ruff to `0.17.8` in `engine/requirements.txt`.
- Put Ruff config in `engine/pyproject.toml`.
- Target Python 3.12.
- Use Ruff’s current default rules.
- Lint engine code and engine tests.
- From `engine`, the local command is the `.venv` Python with `-m ruff check .`.
- In CI, after installing `engine/requirements.txt`, run `python -m ruff check .` from `engine`.

Ruff’s default rules currently report 3 import-spacing findings. Fix these so CI starts green:

- `engine/anonymise_it/start.py`
- `engine/tests/test_engine_start.py`
- `engine/tests/test_missing_tokenizer.py`

### TypeScript: ESLint

- Add ESLint in `app`, with config in `app/eslint.config.js`.
- Use recommended JavaScript rules, recommended TypeScript rules, the stable React hooks `recommended` preset, and the Vite React Refresh preset.
- Lint `app/src`, the screen tests, `app/vite.config.ts`, and `app/eslint.config.js`.
- Teach ESLint the browser, Node, and Vitest globals those files need.
- Ignore `dist` and `node_modules`.
- From `app`, add `npm run lint`. That script fails on warnings.
- CI runs `npm run lint` from `app` after `npm ci`.

A probe of the current screens, using this ESLint setup, finished with no errors and no warnings. If the real project run finds a problem, fix it so CI starts green.

### Rust: Clippy

- Use Clippy’s default rules.
- Check all targets.
- Fail on warnings.
- From `src-tauri`, the local command is `cargo clippy --all-targets -- -D warnings`.
- CI installs the Clippy component with the existing Rust toolchain step, keeps the Tauri Linux packages and the empty `app/dist` folder, then runs the same Clippy command from `src-tauri`.

The current Tauri crate already passes this Clippy check.

## GitHub CI

Keep `.github/workflows/tests.yml`. Keep the current start events, `ubuntu-latest`, read-only `contents` permission, and the rule that jobs stay free of `model.onnx`.

Add lint as the first check in each existing job:

- Python job: Ruff, then pytest. Name: `pytest and Ruff`.
- Screen job: ESLint, then TypeScript typecheck, then Vitest and React Testing Library. Name: `ESLint, typecheck, Vitest, and React Testing Library`.
- Tauri job: Clippy, then `cargo check`. Name: `cargo check and Clippy`.

A lint failure fails that job.

## Local commands

Document these commands in `README.md`:

- Python lint: from `engine`, run the `.venv` Python with `-m ruff check .`
- Screen lint: from `app`, run `npm run lint`
- Tauri lint: from `src-tauri`, run `cargo clippy --all-targets -- -D warnings`

Keep the current test, typecheck, and `cargo check` commands.

On Windows, the `.venv` Python is `.\.venv\Scripts\python.exe`. On Mac, it is `.venv/bin/python`. The README already uses that split for pytest.

## Docs

Update `README.md` and `docs/project-notes.md` so they name:

- Ruff, ESLint, and Clippy
- the local lint commands
- the new CI job checks

## Out of scope

- Format checks, including `ruff format`, Prettier, and `rustfmt`
- Python typecheck, including mypy and pyright
- Type-checked ESLint rules
- Accessibility linting with `eslint-plugin-jsx-a11y`
- The experimental React hooks `recommended-latest` preset
- Git hooks and pre-commit tools
- Auto-fix commands such as `ruff check --fix` and `eslint --fix`
- CSS and HTML linting
- Changes to `.github/workflows/needs-triage.yml` and `.github/workflows/skill-frontmatter.yml`

## Done

This change is done when:

1. A developer can run the three local lint commands after the usual project setup.
2. Those commands pass on the current repo.
3. GitHub CI runs Ruff, ESLint, and Clippy on pull requests and on pushes to `main`.
4. A lint finding fails CI.
5. `README.md` and `docs/project-notes.md` name the new checks.
6. The same lint commands have been run locally, and the result has been reported.

## After approval

1. Add Ruff, ESLint, and Clippy as this PRD describes.
2. Fix current lint findings.
3. Update `.github/workflows/tests.yml`.
4. Update `README.md` and `docs/project-notes.md`.
5. Run the local lint commands, plus the existing pytest, Vitest, typecheck, and `cargo check` commands.
6. Leave the work uncommitted.
