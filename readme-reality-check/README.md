# README Reality Check

A Claude skill by AVemmos. It checks that the files, commands, env var names, relative links and agent1q... addresses your README names are really in the repo. Offline, Python 3.7+ standard library. It runs no command and never opens .env.

## Install
Copy the `readme-reality-check` folder into `~/.claude/skills/`.

## Use
In your repo, ask Claude:
- Check my README against this repo.
- Which commands in my README point at files that are not here?
- Is the agent address in my README the one my code uses?

Without Claude: `python3 readme_check.py` (or pass a README path; add `--json` for JSON). Run `python3 readme_check.py --selftest` first and expect `SELFTEST: 15/15 passed`.

## Output
One line per item: status (FOUND, MISSING, NOT CHECKED), kind, README line, the text, a reason in brackets. Then one line:

`RESULT: README REALITY CHECK | found N | missing N | not checked N | paths N | command checks N | env N | links N | agents N | urls and anchors skipped N`

Exit code 0 = nothing missing, 1 = something missing, 2 = no README found.

## Limits
- FOUND means the file or name exists, not that the command works.
- Only lines starting with a known tool (python, pip, npm, uvicorn, cd, cp ...), `./` or `$ ` are read as commands; other fence lines are ignored.
- Web links and anchors are not checked. Makefile targets and docker are not understood.
- On macOS and Windows a wrong-case file name passes.
- Pattern matching: read the MISSING list before you edit.
- Traced by hand by the author, not run on a live team repo.
