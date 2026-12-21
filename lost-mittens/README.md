# Lost Mittens

A printable lost-and-found poster for the feature you had to cut. A Claude skill plus one offline script. Author: AVemmos.

## What it does

You name the cut feature and, if you like, when you last saw it. `poster.py` writes `poster.html`, one printable page: a big LOST, an SVG mitten on a string, "one dark mode", the last-seen line, a reward and eight tear-off tabs. The small print says where the last-seen line came from: typed, a commit subject, or a stock line.

The joke is about the feature, never a person or a team.

## Install

Copy the `lost-mittens` folder into `~/.claude/skills/`. Needs Python 3.7+ (standard library only). Run `python3 poster.py --selftest` once; expect `selftest: 15/15`.

## Example prompts

- Make a lost mittens poster for dark mode. Last seen Friday, 3 pm, in a branch called maybe-later. Reward: one cookie.
- Lost poster for offline sync, and use git for when we last touched it.
- Lost mittens for our export button. Return it to version 2.

## Without Claude

`python3 poster.py "dark mode" --last-seen "Friday, 3 pm" --reward "one cookie"`

Add `--git` inside a repo (and leave out `--last-seen`) to use the newest commit subject that mentions the feature.

## Honest notes

- `--git` is a text match over the newest 500 commit subjects on the current branch. It reads dates and subjects only, never author names. A match means the words appear, nothing more.
- The script refuses @names and emails. A person's name typed as plain words is left to Claude's judgement, or yours.
- Long feature names are cropped on the tabs. Check print preview.
- Traced by hand by the author, not run on every OS, browser or printer.
- No network, hosting, accounts or API keys.
