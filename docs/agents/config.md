# Agent config

This file lives in the repo being set up. Skills that publish or read issues use it.

## Project notes

Read `docs/project-notes.md` before changing the app, the repo shape, or the agreed defaults. The public app description is in `README.md`.

## Issue tracker

- Uses GitHub Issues: yes
- Open issues: the Issues page of this repo on GitHub

## Triage

Triage covers incoming issues. Pull requests stay off this queue.

Each triaged issue carries one category and one state.

Category labels:

- `bug`
- `enhancement`

State labels:

- `needs-triage`
- `needs-info`
- `ready-for-agent`
- `ready-for-human`
- `wontfix`

Tickets created by `to-spec` and `to-tickets` skip triage. Apply `ready-for-agent`.

## Wayfinder labels

- `wayfinder:map`
- `wayfinder:research`
- `wayfinder:prototype`
- `wayfinder:grilling`
- `wayfinder:task`
