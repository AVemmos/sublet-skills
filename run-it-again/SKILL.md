---
name: run-it-again
description: Writes RUNBOOK.md for a Python project from a static scan of the repo, so it can be restarted weeks later. Use when the user asks for a runbook or how-to-run-it-again notes, asks which Python version, packages, environment variables, entry point or port a repo needs, or is archiving or cloning a hackathon project. Never runs the project and never reads .env values.
---

# Run It Again

Author: AVemmos. Turns a repo into RUNBOOK.md: what it needs, how to set it up, how to start it, how to tell it is alive. The script finds facts, you write the steps, and anything not found becomes a TODO.

## Steps

1. The script is `runbook.py` in this skill's folder (usually `~/.claude/skills/run-it-again/`). Call it by its full path and keep the user's project as the working directory. Try `python3`, then `python`.
2. First use on a machine: `python3 <skill folder>/runbook.py --selftest`. The last line should be `SELFTEST 12/12` (exit 0; a failure exits 1). Anything else: tell the user and treat the scan as unverified.
3. Scan: `python3 <skill folder>/runbook.py <project folder>` (`.` if omitted; `--json` gives the same data as JSON). Exit 0 means the scan finished, not that nothing is missing. Exit 2 means the path is not a folder. What is missing is under TODO and in the last line, `RUNBOOK SCAN: ...`.
4. Open only the files and lines the report names, plus the README, to work out the commands. Never open `.env`. If the user pastes a secret, keep it out of the file.
5. If `RUNBOOK.md` exists, show what would change and ask before replacing it. Then write it in the layout below.
6. Do not install, run, commit or create `.env.example` unless asked. If the user asks you to run the smoke test, do it and record the date and what happened.

## Rules for the file

- Source: every command cites `file:line` from the report or README, or ends with `(inferred, not run)`.
- Versions: copy specs as scanned. Never invent a version. If packages lack an exact version and there is no lock file, keep the TODO: on a machine where it still works, run `pip freeze > requirements.lock.txt`.
- Python: "project asks for" comes from the pin lines. "scanner ran on" is only this machine; label it so.
- Environment: a table of name, REQUIRED or default, where read, in example file. Names only; the value column is always `<set it>`. Never copy a default from code. REQUIRED means at least one read has no default. JS/TS `process.env.X` names are listed as REQUIRED because defaults are not checked there.
- Run: main guard or run call -> `python <file>`. Procfile, Dockerfile and script lines go in as written. `app object` lines are hints (e.g. `uvicorn module:app`) and always marked inferred.
- Ports: list each with file:line. Two different ports are both listed, not one chosen.
- Smoke test: one command and the expected sign of life (e.g. `curl localhost:<port>`, or the agent address line in the log). Inferred unless the README states it. Never write that it passes.
- TODO: every script TODO appears as `- [ ] TODO: ...`, plus your own.
- Outside agents: if the report says DEPENDENCIES.md found (from Still Standing), read it and copy its agent names and "If offline" lines; do not re-derive them. Otherwise write "not recorded".
- End with the script's `RUNBOOK SCAN:` line, unchanged, and the scan date.

## Layout

```
# RUNBOOK: <project>
Static scan on <date>. Nothing here was executed.
## 1. Needs (Python, packages)
## 2. Setup
## 3. Environment
## 4. Run
## 5. Smoke test
## 6. Outside agents
## 7. TODO
RUNBOOK SCAN: ...
```

## Limits to say out loud

It is a static scan and proves nothing runs. Not detected: env vars read through settings libraries (pydantic settings, decouple, dotenv_values) or computed names, ports held in env defaults or docker-compose, package.json scripts, system packages. Comments and docstrings count as code. pyproject parsing is simple. Ask the user about these and mark their answers "stated by you".
