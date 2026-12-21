# Hackathon Time Capsule

A Claude skill that seals a letter from your team today to your team in six months. Other keepsakes look back; this one looks forward. Author: AVemmos

## What you get

Claude reads your README and commit subjects (read-only, no author names), asks three questions (what you hope still works, what you would tell yourselves, one prediction) and drafts a short letter from your words. After your yes, `capsule.py` writes `CAPSULE.md` with:

- an open-on date six months out
- commits, first and last commit time, counted from one dates-only `git log` call
- the letter and answers folded in ROT13
- a SHA-256 seal line

## Install

Copy the `hackathon-time-capsule` folder into `~/.claude/skills/`. Needs Python 3.7+ (standard library only). git is optional.

## Example prompts

- Make a time capsule for team Snow Day Crew, project Snow Day Planner
- Seal it for 12 months instead
- Open our capsule
- Was our capsule edited? The seal we kept is <paste>

## Without Claude

```
python3 capsule.py --selftest        # expect SELFTEST: 16/16
python3 capsule.py seal --team "Snow Day Crew" --project "Snow Day Planner" --answers answers.json
python3 capsule.py open              # add --early to open before the date
python3 capsule.py verify --kept <seal you kept>
```

`answers.json`: `{"hope": "...", "tell": "...", "prediction": "...", "letter": "..."}`. Missing keys are written as (left blank).

## Honest limits

- ROT13 is wax, not a lock. Nothing stops you opening early; the script only tells you how early.
- The seal line in the file catches accidental edits. A deliberate edit can rewrite it, so keep a copy of the seal elsewhere and check with `--kept`.
- Nothing reminds you in six months. Set a calendar entry.
- Commit facts cover the current branch, template or fork commits included, with times as each commit recorded them. No git: no commit facts, nothing estimated.
- The letter rules (no invented facts, no jokes about people) are instructions Claude follows, not code.
- Traced by hand by the author, not run on every OS. Run the selftest first.
