---
name: readme-reality-check
description: Use when the user wants to know whether their README still matches the repo, usually before making it public or linking it from a portfolio. Triggers - "check my README against the repo", "are the files, commands, env vars and agent addresses in my README real", "is my setup section stale". Runs readme_check.py (offline, standard library) and reports every named item as FOUND, MISSING or NOT CHECKED. Not for writing-quality reviews or for checking claims against web links.
---

# README Reality Check

Author: AVemmos. The script decides what exists; you report it and propose README edits.

## Steps
1. First use: `python3 readme_check.py --selftest` (try `python` if `python3` is absent). Expect `SELFTEST: 15/15 passed`. If not, say so and stop. The selftest builds a throwaway folder in the system temp dir and removes it; a normal run writes nothing.
2. In the user's repo run `python3 <skill folder>/readme_check.py` (optionally a README path; that README's folder is the repo root). `--json` gives the same items as JSON. Exit code 0 = nothing missing, 1 = something missing, 2 = no README.
3. Paste the `RESULT:` line unchanged. Never state your own count.
4. Show every MISSING line. For each, read that README line and propose the smallest README edit: correct the path (the note may say `but there is src/x.py`), add the missing `cd`, drop a stale mention, or leave a `TODO`. Ask before editing.
5. Summarise NOT CHECKED items by the reason in brackets. It means neither fine nor broken.
6. After edits, re-run and paste the new `RESULT:` line.

## What each kind means
- path: a backticked token with a slash or a known file extension. A bare file name that exists deeper in the repo is FOUND with `at <path>`.
- command: a line in a shell fence, or a backticked command, that starts with a known tool (python, pip, npm, uvicorn, cd, cp ...), `./` or `$ `. Checked strictly from the fence's current folder (`cd` is followed inside one fence): script arguments, `cd` targets, `-r` files, `python -m` modules that live in the repo, `uvicorn module:app`, `npm run <script>` against package.json.
- env: a backticked `ALL_CAPS_NAME` with an underscore, or `NAME=` / `$NAME` in a shell or env fence. FOUND when the name is a whole word in another repo file (code, .env.example).
- link: relative Markdown links and `src` / `href` values.
- agent: `agent1q...` addresses. FOUND only when another file (for example agents.json) holds the identical address.

## Rules
- Edit the README only, and only after a yes. Never create or rename a file, or add an env var, to make a check pass.
- Never run README commands to verify them and never open `.env`.
- Agent address MISSING: never complete or correct an address from memory. Ask for it. An own agent's address computed from a seed at run time is in no file; report it as not confirmed by the repo.
- `(docs only)`: the name appears only in .md, .rst or .txt files such as RUNBOOK.md. Say it is weak evidence.
- FOUND means the file or name exists, not that the command works.

## Limits to mention when relevant
Fence lines that start with an unknown tool are ignored, not counted. Web links and #anchors are skipped (counted only). Any backticked ALL_CAPS_NAME is treated as an env var. `uvicorn --app-dir`, Makefile targets and docker are not understood. Paths under venv, node_modules, dist, build and similar are NOT CHECKED. On macOS and Windows a wrong-case file name passes. Command lines are printed as the README has them (a leading NAME=value is dropped); for every other file only file:line is printed.
