# Project: skill-shelf

Stephen's global rules load separately and always apply. This file holds only what is specific to this repo.

## This project

- **End result:** a shelf of merged skills, and a picker that reads a planning conversation and puts only the right few into a project
- **Stack:** Markdown and JSON. Python only for the installer and checks
- **Out of scope:** importing whole skill collections, and skills that run scripts

## How this repo works

- Requirements live in `docs/requirements.md`. Tag each test with the ID it proves.
- Write the plan in `docs/plan.md` before coding.
- Keep `STATUS.md` current. It feeds the stand-up.
- Check your work with `scripts/check.sh` before opening a PR.
- `shelf/` is inert. Nothing in it may load by itself, so never move it under `skills/` or `.claude/skills/`.
- `shelf/cards/` decides what gets picked. When a pick is wrong, change the card, not the sample plan.
- After changing a card, run `skills/pick/shelf.py build`. Never edit `shelf/index.md` or a `NOTICE.md` by hand.
- This repo is meant to be public. Sample plans and cards never hold real names of clients, employers, people or systems.
- Add or merge skills by following `skills/stock/SKILL.md`, including its licence and safety checks.
