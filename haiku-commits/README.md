# Haiku Commits

Your staged changes as a 5-7-5 commit message, with the syllables counted by a script instead of guessed. A small Claude skill by AVemmos.

## What it does

Ask for a haiku commit in any git repo. Claude reads `git diff --staged` (read-only), writes a three-line haiku that still names the real change, adds a plain one-line summary for the commit body, runs `haiku_check.py` on the three lines and shows you the ready `git commit` command. It commits only when you say "commit it".

```
Staged changes settle
JSON parser learns to wait
one retry, then calm

PLAIN: Add one retry to JSON parser on timeout
HAIKU CHECK: 5-7-5 | target 5-7-5 | OK
COMMIT (not run): git commit -m "Staged changes settle / JSON parser learns to wait / one retry, then calm" -m "Add one retry to JSON parser on timeout"
```

## Install

Copy the `haiku-commits` folder into `~/.claude/skills/`. Needs git and Python 3 (standard library only). No network, hosting, accounts or API keys.

First run: `python3 haiku_check.py --selftest` (expect 18/18).

## Example prompts

- Haiku my staged changes
- another
- plain first (ordinary subject line, haiku in the body)
- show counts
- commit it
- Haiku this diff: <paste a diff>

## Without Claude

```
python3 haiku_check.py "Staged changes settle" "JSON parser learns to wait" "one retry, then calm"
python3 haiku_check.py --say sql=2 "line one" "line two" "line three"
```

It prints every word with its count and a final `HAIKU CHECK:` line. Exit code 0 means 5-7-5, 1 means a line missed. `*` marks a word from the spoken-word table (JSON 2, CSV 3, API 3), `?` marks an acronym spelled out letter by letter or a number.

## Kind by design

No jokes about people, authors or code quality. No names, emails, hashes or keys from the diff in the poem. Nothing the diff does not show.

## Honest notes

- Syllable counting is a heuristic for English. Read the haiku aloud once; fix a miscounted word with `--say word=n`.
- The check proves the count, not that the poem is good.
- The haiku sits on one line with slashes in the subject, so it can pass 72 characters. Use "plain first" if your repo has commit rules.
- A large or mixed diff gets a haiku about its main change, with a NOTE saying so.
- The "never commit unless asked" rule is an instruction Claude follows, not a technical lock. The script itself never touches git and writes no files.
- Traced by hand by the author, not run on every OS or shell.

Author: AVemmos
