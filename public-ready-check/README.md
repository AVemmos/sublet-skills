# Public-Ready Check

Scan a repo and its git history for keys, uAgent seeds and .env files before you make it public. A Claude skill by AVemmos.

## What it does
- `public_check.py` (Python 3.7+ standard library, no network, read-only) scans tracked files and every added line in `git log -p --all`.
- It flags sk- keys, GitHub tokens, AWS access key ids, JWTs, private-key blocks, seed / mnemonic / private-key / password / token assignments, 64-hex strings, committed `.env` files and files over 10 MB.
- It prints file, line and commit with the value masked, marks `HISTORY ONLY` when a secret left the files but not the commits, and ends with one `RESULT:` line.
- Claude then writes the fix list: rotate, move to an env var, `.gitignore` plus `.env.example`, and your options for history.

## Install
Copy the `public-ready-check` folder into `~/.claude/skills/`. Needs Python 3 and git. Check it once:

    python3 ~/.claude/skills/public-ready-check/public_check.py --selftest

Expect `selftest: 12/12`.

## Example prompts
- Is this repo ready to go public? Check the files and the git history.
- Did I ever commit my agent seed or a .env file?
- Check for secrets, then move what you find into environment variables.

Works without Claude: `python3 public_check.py /path/to/repo` (flags: `--no-history`, `--max-mb=N`). Exit code 1 means findings, 0 means none.

## Honest limits
Pattern matching only; a clean result is not a guarantee. It misses keys with no known shape, unquoted values outside .env files and secrets split across lines. It does not rotate keys or rewrite history. A 64-hex match may be a harmless hash, so it is listed as REVIEW. Traced by hand by the author, not run on a live team repo.
