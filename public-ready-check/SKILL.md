---
name: public-ready-check
description: Offline scan of a local git repo and its full commit history for hardcoded API keys (sk-, ghp_, AKIA, JWTs, private-key blocks), uAgent seeds and mnemonics, 64-hex strings, committed .env files and oversized files, followed by a fix list. Use when the user is about to make a repo public, push it to GitHub, link it from a submission or resume, or asks whether a key, token, seed or .env file was ever committed.
---

# Public-Ready Check

Author: AVemmos. The script finds, counts and masks; you explain and plan the fixes.

## 1. Run the script
`public_check.py` sits in this skill's folder, next to this SKILL.md, not in the user's project. Call it by its full path with the repo as the argument:

    python3 ~/.claude/skills/public-ready-check/public_check.py /path/to/repo

Use `python` if `python3` is missing, and adjust the path if the skill is installed elsewhere. On first use run it with `--selftest` instead of a path and expect `selftest: 12/12`. If it prints anything else, say so and do not present its results as checked.

It is read-only and offline: `git ls-files`, `git log -p --all`, `git check-ignore` and file reads. Exit code 1 means findings, not a crash; 0 means none; 2 means a bad path. Flags: `--no-history` (files only), `--max-mb=N` (large-file limit, default 10).

## 2. Report
- Paste the `RESULT:` line unchanged. Never replace it with your own count.
- List each finding as printed: level, kind, masked value, file:line, commit.
- Never print a full secret. If you open a file to understand a finding, refer to it by file:line and the masked form, and do not quote the line.

## 3. Fix list, in this order
1. **Rotate** every KEY and SEED that is in a commit, if the repo was ever pushed or shared. Deleting a line does not un-leak it. A key: revoke and reissue at the provider. A uAgent seed: the seed fixes the agent's address, so a new seed means a new address; list the places that show the old address (README, listing, calling code) for the user to update.
2. **Move it out of the code**: read it from an environment variable (e.g. `os.environ["AGENT_SEED"]`), add `.env` to `.gitignore`, and write `.env.example` with the variable names and empty values. Offer the edits; make them only after a yes.
3. **[ENV] tracked by git**: `git rm --cached <file>` keeps the local file and stops tracking it.
4. **HISTORY ONLY, or anything listed under commits**: the value is still in history. Give three options and let the user choose: (a) rotate and leave the dead value in history, enough for most hackathon repos; (b) publish a fresh repo from a copy of the files without `.git`; (c) rewrite history with `git filter-repo` and force-push. Do not run (b) or (c) unless explicitly asked. This skill never rewrites history.
5. **REVIEW**: needs a human eye. A 64-hex string is often a SHA-256 hash, but under a name like key or seed it is a private key. Say which you think it is and why; the user decides.
6. **[BIG]**: GitHub blocks files over 100 MB and warns above 50 MB; suggest `.gitignore` or a release asset.
7. **[NOTE]** lines: act on them (add `.env` to `.gitignore`; no git means history was not scanned).

After any fix, re-run and paste the new `RESULT:` line.

## 4. Always state the limits
Pattern matching only: a clean result is not a guarantee. It misses keys with no known shape, unquoted values outside `.env` files (YAML, shell exports), secrets split across lines, binary files, files over 2 MB, lock files and anything past the first 4000 characters of a line. Values that look like placeholders (your, example, xxx, changeme) are skipped and only counted. History means local refs; a shallow clone shows less. If the user pastes a snippet instead of a repo, you may read it yourself, but label that as your reading, not a script result.
