# Run It Again

A Claude skill that writes RUNBOOK.md for your project: which Python, which packages, which environment variable names, which entry point and port, with setup, run and smoke-test steps. Facts come from `runbook.py`, a read-only scan of the repo. Anything it cannot find becomes a TODO.

Author: AVemmos

## Install

Copy the `run-it-again` folder into `~/.claude/skills/`. Needs Python 3.7+. Standard library only: no network, accounts or API keys.

## Example prompts (in your project folder)

- Write a RUNBOOK.md so I can run this again in a month.
- Which env vars and port does this repo need?
- We added a Procfile. Update the runbook.

## Without Claude

```
python3 runbook.py --selftest     # expect: SELFTEST 12/12
python3 runbook.py .              # the report
python3 runbook.py . --json       # same data as JSON
```

The report ends with a count line, for example:
`RUNBOOK SCAN: python pin yes | deps 2 (exact 1) | env 3 (required 2) | entry files 2 | ports 2 | todo 2`

Exit code 0 means the scan finished (read the TODO count); 2 means the path is not a folder.

## What it reads

- `.python-version`, `runtime.txt`, `pyproject.toml`, `requirements*.txt`, lock file names
- Env var names in `.py` files (`os.environ[...]`, `os.environ.get`, `os.getenv`) and `process.env.X` in JS/TS, plus names in `.env.example`
- Main guards, run calls, Procfile, Dockerfile CMD, project scripts, port numbers
- Whether a Still Standing `DEPENDENCIES.md` is present

It never opens `.env`, never prints an env value or a default, and does not print requirement lines that contain options or URLs. Hidden folders, `node_modules`, `venv`, `dist` and `build` are skipped.

## Honest limits

- Static scan. It does not run your project, so it cannot say the steps work.
- Not detected: env vars read through settings libraries or computed names, ports held in env defaults or docker-compose, package.json scripts, system packages.
- Comments and docstrings count as code. pyproject parsing is simple.
- Traced by hand by the author, not run on a live team repo. Run the selftest first.
