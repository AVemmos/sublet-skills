---
name: commit-advent-calendar
description: Builds advent.html, a self-contained 24-door advent calendar where each door opens on one of the project's real git commit subjects. Use when the user asks for a commit advent calendar, an advent calendar of their repo, git log or commits, or "24 doors" from their commit history as a festive offline keepsake or closing slide. Not for carols, changelogs or release notes.
---

# Commit Advent Calendar

Author: AVemmos. `advent.py` (beside this file; Python 3 standard library, no network) builds the page. You run it, check the result is kind and private, and hand over the file.

## Steps

1. Once per session run `python3 advent.py --selftest` (use `python` if `python3` is missing). Expect `11/11`. On any FAIL, show the line and stop.
2. Build from the project folder:
   - Git repo: `python3 <this folder>/advent.py --title "Project Name"`. The script makes one read-only call, `git log -n 80 --no-merges --pretty=format:%s`, and writes `advent.html`.
   - No git, or a pasted log: save the lines unchanged to a file and run with `--paste log.txt` (`--paste -` reads stdin). Lines are taken newest first, as git prints them; add `--oldest-first` if the user says otherwise.
3. Privacy read-through. The script hides emails, links, @mentions, hashes and long key-like strings and drops merge lines. It cannot recognise a person's name typed as plain words. Read the same subjects yourself; if one names a person or looks private, say which one and offer to rebuild in paste mode without that line. Do not remove lines silently.
4. Report: repeat the script's last line (doors with a commit, doors with a snowflake), give the file path, and mention the "Open or close all doors" button for screenshots and that printing shows every door open.

## How it works

- Door 1 is the oldest of the last 24 commits; the highest filled door is the newest. With a full 24, door 24 wears a star.
- Fewer than 24 commits: the remaining doors hold a snowflake and "A quiet, snowy day." Zero commits still makes a calendar.
- Doors are shuffled on the page; the same title gives the same layout. `--in-order` lays them out 1 to 24.
- Icons rotate by door number and say nothing about the commit.
- Other flags: `--out FILE`, `--repo PATH`, `--force` (needed to overwrite a file the script did not make).

## Rules

- Doors show real subjects as written (trimmed at 90 characters). Never reword them to be funnier and never invent commits to fill doors.
- Kind by design: no jokes about commit messages, typos, commit times or people. "wip" gets a door like any other.
- No author names, emails or hashes on the page, even if asked for a "who did what" version; offer the plain calendar.
- Git stays read-only. Do not add, commit or push `advent.html` unless asked. Doors are not date-locked.
- Quote only numbers the script printed. For a slide caption, offer one line such as "24 doors, N of them ours so far", N from the script's output.
