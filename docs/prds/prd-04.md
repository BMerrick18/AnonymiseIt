# PRD 04: harden the URL rule

This PRD is the agreed hardening spec for the uncommitted issue 10 work. Review and edit this file before tickets are published.

The first-build URL rule in `docs/prds/prd-01.md` stays. This PRD records the URL writings, trailing cleanup, left boundary, and overlap wiring agreed after the issue 10 review.

`docs/project-notes.md` and `README.md` stay as they are until this PRD is reviewed. After that review, those files will be updated if this review keeps a product rule change.

## Problem

Issue 10 replaces a URL with `[URL]`. The review found three spec misses, one related quote miss, and one Standards finding:

- `See <https://example.com/notes> today.` becomes `See <[URL] today.` The span includes the closing `>`.
- `See https://en.wikipedia.org/wiki/Python_(programming_language) today.` becomes `See [URL]) today.` The balanced closing parenthesis is stripped.
- `notwww.example.com` becomes `not[URL]`, because `www.` can match inside a longer token.
- `See "https://example.com/notes" today.` becomes `See "[URL] today.` The span includes the closing quote.
- `find_uk_rule_spans` now nests `spans_outside`, `spans_outside_emails`, and `spans_outside_longer`. That overlap wiring is harder to read than the earlier email-only path.

If this path is committed as it is, wrapping punctuation can disappear from the cleaned paste, a Wikipedia-style URL can leave a stray `)`, and a longer token can be cut in the middle.

## Solution

Harden the URL rule on `feat/issue10-urls` before that branch is committed.

- Keep catching `https://`, `http://`, and `www.` writings.
- Clean trailing punctuation so wrapping marks stay in the paste and balanced closers stay in the URL.
- Match a URL only when it does not start inside a longer ASCII token.
- Flatten the overlap wiring, and keep today’s win rules.

## How to build

- Do this work on `feat/issue10-urls`, on top of the current uncommitted issue 10 changes.
- Use test-driven development: write the failing test first, then only enough code to pass it.
- Test behaviour through public seams. Python tests use pytest.
- After this PRD is reviewed, publish a spec and tickets. Hand one ticket at a time to a new agent.
- Leave the work uncommitted until review.

## Audience

Developers who clone https://github.com/BMerrick18/AnonymiseIt, run the app locally, and open pull requests.

## Current state

The issue 10 work is uncommitted on `feat/issue10-urls`. Issue 9 is still open and is not on `main`. Issue 10 was built on top of that NHS-numbers commit.

The URL rule already:

- replaces `https://`, `http://`, and `www.` URLs with `[URL]`
- keeps the same placeholder for the same original URL
- leaves sentence punctuation after a URL, including a wrapping `)`, in the paste
- leaves an email as `[EMAIL]`
- replaces a URL that contains an email or a phone number once as `[URL]`
- still runs the earlier rules: emails, postcodes, phones, National Insurance numbers, and NHS numbers

The matcher lives in `engine/anonymise_it/countries/uk/urls.py`. Overlap wiring lives in `find_uk_rule_spans` in `engine/anonymise_it/countries/uk/__init__.py`.

Issue 13, **Use the identifier model when model.onnx is present**, already owns the combined-stretch overlap rule: redact the combined stretch, the longer span’s label wins, and a rule wins only when the two spans are the same length.

## Agreed fixes

### URL writings

The rule catches these writings, in any letter case:

- `https://`
- `http://`
- `www.`

After that start, the rule takes the rest of the non-space token. There is no extra host or TLD check. `https://localhost` and `www.example` still count.

A match is dropped when nothing remains after `https://`, `http://`, or `www.`. `See https://. today.` stays `See https://. today.`

Bare domains such as `example.com` stay in the paste. `ftp://`, `file://`, `ssh://`, `mailto:`, and other schemes stay out of this PRD.

### Left boundary

`https://`, `http://`, and `www.` match only when the previous character is not an ASCII letter, digit, or underscore.

These stay intact:

- `notwww.example.com`
- `prefixhttps://example.com/notes`
- `prefix_https://example.com/notes`

These still match:

- `www.example.com` at the start of the paste
- `(www.example.com)`
- `,www.example.com`
- `caféwww.example.com`

### Trailing cleanup

Cleanup works from the end of the match until no strippable character remains. A URL can pick up more than one wrapping or sentence mark.

These characters are stripped from the end:

- `.`
- `,`
- `;`
- `:`
- `!`
- `?`
- `>`
- `}`

A trailing `)` stays in the URL when it closes a `(` that is still open inside that URL. Otherwise it is stripped. The same rule applies to `]` and `[`.

A trailing quote is stripped only when the matching opening quote is the character immediately before the URL. The pairs are:

- `"` with `"`
- `'` with `'`
- `“` with `”`
- `‘` with `’`

A mismatched closer stays in the URL span. A space between the opening quote and the URL means the later quote is not treated as wrapping.

Agreed examples:

- `See <https://example.com/notes> today.` becomes `See <[URL]> today.`
- `See "https://example.com/notes" today.` becomes `See "[URL]" today.`
- `See “https://example.com/notes” today.` becomes `See “[URL]” today.`
- `See https://en.wikipedia.org/wiki/Python_(programming_language) today.` becomes `See [URL] today.`
- `See (https://example.com/notes) today.` becomes `See ([URL]) today.`
- `See https://[::1] today.` becomes `See [URL] today.`
- `See https://example.com/?q="x" today.` becomes `See [URL] today.`
- `See https://example.com/it's today.` becomes `See [URL] today.`
- `See https://example.com/notes>.` becomes `See [URL].`
- `See {https://example.com/notes} today.` becomes `See {[URL]} today.`

The replacement original is the cleaned URL text.

### Overlap wiring

`find_uk_rule_spans` gives each kept list a name, reuses `spans_outside`, and removes the duplicate `spans_outside_emails`.

The overlap helpers stay in `engine/anonymise_it/countries/uk/__init__.py`.

Today’s win rules stay:

- A longer URL beats an email.
- An email of the same or greater length beats a URL.
- Emails and URLs beat postcodes, phones, National Insurance numbers, and NHS numbers.
- An NHS number beats a phone number that covers the same digits.

The losing span is dropped. This PRD does not merge overlapping spans into one combined stretch. That combined-stretch resolver stays on issue 13.

The detector still returns spans in the current order: kept emails, postcodes, phones, National Insurance numbers, NHS numbers, then URLs.

## Tests

Keep the existing URL pytest checks, and keep the earlier rule checks.

Add detector and engine anonymise checks for:

- a wrapping `<...>` pair around a URL
- a wrapping ASCII quote pair around a URL
- a wrapping curly quote pair around a URL
- a Wikipedia-style URL with a balanced closing parenthesis
- an IPv6 URL such as `https://[::1]`
- `notwww.example.com` staying unmatched
- `prefixhttps://example.com/notes` staying unmatched
- `https://.` staying unmatched
- a URL that ends with a quoted query value, such as `https://example.com/?q="x"`
- mixed trailing marks such as `https://example.com/notes>.`

Existing overlap checks stay: an email stays `[EMAIL]`, and a URL that contains an email or a phone number is replaced once as `[URL]`.

Window tests stay skipped. The result box already shows the engine text.

Engine tests still run without `model.onnx`.

The existing local commands stay:

- From `engine`, run the `.venv` Python with `-m pytest`
- From `engine`, run the `.venv` Python with `-m ruff check .`

## Out of scope

- Bare domains such as `example.com`
- `ftp://`, `file://`, `ssh://`, `mailto:`, and other schemes
- An extra host or TLD check
- IP addresses
- Payment card numbers
- The ONNX model
- The combined-stretch overlap resolver
- Playground restore, redact, and Copy confirmation
- Updating `docs/project-notes.md` and `README.md` before this PRD is reviewed
- A new overlap module

## Done

This change is done when:

1. `See <https://example.com/notes> today.` becomes `See <[URL]> today.`
2. `See "https://example.com/notes" today.` becomes `See "[URL]" today.`
3. `See https://en.wikipedia.org/wiki/Python_(programming_language) today.` becomes `See [URL] today.`
4. `notwww.example.com` stays `notwww.example.com`.
5. `https://`, `http://`, and `www.` URLs still become `[URL]`.
6. Earlier rule replacements still work.
7. `find_uk_rule_spans` uses named lists and `spans_outside`, and `spans_outside_emails` is gone.
8. Today’s overlap win rules still hold.
9. The new pytest checks pass, and the existing local pytest and Ruff commands pass.

## After approval

1. Publish a spec and tickets from this PRD.
2. Hand one ticket at a time to a new agent.
3. Build on `feat/issue10-urls`.
4. Leave the work uncommitted.
