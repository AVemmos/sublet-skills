---
name: sled-run
description: Makes sledrun.html, a one-file offline browser game where a sled dodges snowdrifts labelled with the project's package names (read from requirements*.txt, pyproject.toml or a typed list). Use when the user asks for a sled run, a dependency game, a playable closing slide or something fun for the demo table. Not a dependency audit.
---

# Sled Run

Author: AVemmos. A toy, kind by design.

## What it makes
`sledrun.py` (Python 3.7+, standard library, no network) writes `sledrun.html`: a three-lane canvas game. Arrow keys or A/D, or tap a side. Drifts carry package names and the score is metres. The course is seeded by the project name: same name, same course. A different name list changes the labels only. Every row leaves a lane open. The script writes only the `--out` file.

## Steps
1. Find `sledrun.py` beside this file. Try `python3`, then `python`.
2. First time: `python3 sledrun.py --selftest`, expect `SELFTEST: 12/12`. It checks the generator (name parsing, escaping, seeding), not the game in a browser. If it fails, show the FAIL lines and stop.
3. In the user's project folder: `python3 <skill folder>/sledrun.py "Project Name"`. If no name is given the folder name is used; say so.
4. Paste the script's `SLED RUN:` and `names:` lines unchanged. Never count or list names yourself.
5. Tell the user to open sledrun.html in a browser. You cannot open or play it; do not say you did.

Flags: `--dir`, `--names "a,b,c"`, `--out`, `--force`.

## Where names come from
Read: top-level `requirements*.txt`, and in `pyproject.toml` the `[project] dependencies` array and the `[tool.poetry.dependencies]` keys. Names only: versions, extras, markers, URLs and hashes are dropped. `-r`/`-e` lines, comments and URL-only lines are skipped.

Not read: optional-dependencies, dependency groups, setup.py, setup.cfg, Pipfile, other lock files, subfolders, package.json. For those, read the manifest yourself and pass the names with `--names` (names only; drop any `@scope/` prefix).

Limits: first 40 distinct names, each cut at 16 characters. A character other than a letter, digit, `.`, `_` or `-` ends the name. If no names are found, six built-in winter words are used and the SLED RUN line says so. Never invent package names.

## Before a projector
Package names appear on screen. Show the `names:` line and ask whether any internal name should stay out. If so, re-run with `--names` listing the rest.

## Kind rules
- The game says which drift stopped the sled, nothing more. Add no jokes about the packages, how many there are, code quality, people, teams or sellers. A long list is a long hill.
- Do not present the score as a measure of anything.

## Requests
- "Different course": pass a different title, e.g. "Snow Day Planner, night run".
- "Use these names": `--names`.
- Restyle (colours, sled): edit the PAGE template only when asked, re-run `--selftest`, and say the result is untested in a browser.
- An existing sledrun.html the script did not write is not overwritten without `--force`; ask first.

## Honest limits
Best score lives in memory; a reload clears it. No sound, no saved data, no network. Not tested on every browser or phone: the user should open it on the demo machine first.
