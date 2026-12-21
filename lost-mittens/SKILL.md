---
name: lost-mittens
description: Makes a printable lost-and-found poster (poster.html, one page, SVG mitten, tear-off tabs) for a feature that was cut from a hackathon project or demo. Use when the user asks for a lost mittens poster, a LOST poster or a missing-feature poster, or wants a light, kind way to show a cut, dropped or postponed feature on a slide, in a retro or in a README. Not for real lost property, bugs or outages.
---

# Lost Mittens

Every project has a feature that did not make the demo. This skill gives it a lost-and-found poster. Author: AVemmos.

## Steps

1. Get the feature name as the team says it ("dark mode", "offline sync"). If none was given, ask once. Do not pick one from the repo yourself.
2. Take last seen, reward and home (where to return it) only from the user. Never invent a time, a branch or a commit. For anything not given, leave the flag off: the script prints a stock line and labels it as one.
3. Run poster.py from this skill's folder (python3, else python) with the user's project as working directory:
   `python3 poster.py "dark mode" --last-seen "Friday, 3 pm, in a branch called maybe-later" --reward "one cookie" --home "version 2"`
4. Only when the user asks to use git and gave no last seen: add `--git` from inside their repo. The script makes one read-only call (`git log -n 500 --format=%aI%x09%s`: dates and subjects, no author names) and uses the newest subject that mentions the feature. A typed `--last-seen` always wins.
5. Paste the script's `POSTER:` line unchanged, including its `source:` part. Never state a last seen that the script did not print. Tell the user to open poster.html and print it portrait at 100%.
6. Offer one optional line labelled "Noticeboard announcement (written by Claude)", 30 words or fewer, using only facts the user gave. Shape: "If you see one dark mode near the repo, it is not in trouble. We just miss it."

## Kind by design

- The joke is about the feature, never a person, a team, a seller or anyone's code. Nobody lost it: it was cut on purpose, and the poster says so.
- If a name, last seen or reward names or blames someone ("Sam's broken login", "last seen when Priya deleted it"), do not run it. Offer a rewrite without the person ("last seen on Friday, heading for version 2").
- The script refuses @names and emails, and hides emails, links, @mentions and hash-like strings in a commit subject. A person's name typed as plain words is your judgement, not code: read the `POSTER:` line after `--git`, and if the subject names someone, ask before keeping it or re-run with a typed last seen.
- Rewards stay small and silly (a cookie, a high five). No money.
- Not for bugs, outages, people or real lost property. Say so and stop.

## Flags

`--last-seen TEXT`, `--reward TEXT` (default: one cookie), `--home TEXT` (default: the next version), `--git`, `--out FILE` (default: poster.html), `--force`, `--selftest` (expect 15/15).

## Honest limits

- `--git` is a text match on commit subjects with case, spaces and dashes ignored, over the newest 500 commits on the current branch. A match means the words appear, not that the commit was about the feature. Names under 3 letters are not searched.
- No git, or no match: the small print on the poster says so and nothing is estimated.
- It will not overwrite a file it did not make unless `--force` is given.
- Long feature names are cropped on the tear-off tabs. Not tested on every browser or printer: check print preview.
