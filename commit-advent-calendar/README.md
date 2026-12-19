# Commit Advent Calendar

A small offline Claude skill. Your last 24 commit subjects become `advent.html`: 24 numbered doors, each opening on one real commit with a small winter icon. Fewer than 24 commits leaves the other doors holding a snowflake.

## Install

Copy the `commit-advent-calendar` folder into `~/.claude/skills/`. Needs Python 3.7+ (standard library only). No network, accounts or API keys.

## Example prompts

- Make a commit advent calendar for my project Snow Day Planner
- Advent calendar of my commits, doors in order
- Make an advent calendar from this log: <paste>

## Without Claude

```
python3 advent.py --selftest          # expect 11/11
python3 advent.py --title "My Project"
git log --pretty=format:%s | python3 advent.py --paste - --title "My Project"
```

Flags: `--in-order`, `--out FILE`, `--repo PATH`, `--oldest-first` (paste mode), `--force`.

## Honest notes

- Reads commit subjects only, in one read-only `git log` call. No author names, emails or hashes are shown.
- Scrubbing is pattern-based (emails, links, @mentions, hash-like and key-like strings, merge lines). It cannot spot a person's name typed as plain words, so read the doors before sharing.
- Doors are not date-locked and a reload closes them. Subjects over 90 characters are trimmed. Emoji icons vary by system.
- Not tested on every browser or printer. Open it where you will show it.

Author: AVemmos
