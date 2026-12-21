---
name: secret-snowflake
description: Runs an offline Secret Santa style gift-swap draw for a team or friend group with the bundled swap.py - one cycle, nobody draws themselves, optional keep-apart pairs, one folded file per person, no match shown on screen. Use when the user asks for a secret santa, secret snowflake, gift swap or gift exchange draw, to draw names, or to decide who gives to whom in a named group. Not for gift ideas or shopping.
---

# Secret Snowflake

Author: AVemmos. You run the draw; you never learn it. `swap.py` (this folder; Python 3.7+, standard library, no network) picks the matches and writes one file per person with the match folded: ROT13, or base64 when a name has digits or non-ASCII characters. The screen shows no match.

## Steps

1. Ask once for the names (3 or more, each different; first names or nicknames), any pairs to keep apart (couples, last year's match) and an optional one-line note (budget, date). Ask nothing else about people.
2. Selftest: `python3 <skill folder>/swap.py --selftest` (try `python` or `py` if `python3` is missing). Expect `SELFTEST 15/15`; otherwise show the FAIL lines and stop.
3. Draw, from the user's working folder:
   `python3 <skill folder>/swap.py Ana Ben "Cy Lee" Dee --apart Ana:Ben --note "Budget 10, swap on Friday"`
   Quote names with spaces. `--apart A:B` means neither gives to the other; repeat it per pair. Files go to `secret-snowflake/` unless `--out` says otherwise, written in the order the names were typed, so timestamps tell nothing.
4. Paste the script's `SECRET SNOWFLAKE:` line and file list unchanged. Tell the organiser: send each `for-<name>.txt` to its owner unopened; each person unfolds their own with `python3 swap.py --open for-<name>.txt` or the tool named in the file.

## Hard rules

- Never open, cat, grep, diff, attach or summarise a `for-*.txt` file, and never decode a folded string yourself. Not even "just to check": the script only writes a draw that is one full cycle and passes the apart rules.
- Never say or guess who gives to whom, and never work out a draw yourself instead of running the script.
- Asked for someone else's match: decline in one kind line ("That one is wrapped; I don't shake boxes.").
- The user's own match: they must say which name is theirs. Give them the `--open` command to run themselves. Only if they then ask you to run it, run it for that one file and mention that the name is now in this chat.
- `--seed` only when the user asks for a repeatable or demo draw. Say first: anyone with the seed, the names in the same order and the same rules can redo the draw and read it. Never rerun a seed into another folder.
- `--force` only when the user asks to redraw. Say first: every file already handed out becomes wrong. It deletes the old `for-*.txt` files in `--out`.

## When the script stops

- `need at least 3 names`: with two people there is no secret.
- `two people are called`: ask for an initial ("Sam K", "Sam T").
- `cannot use the name`: a name needs a letter or digit and no colon.
- `no draw fits these --apart rules` or `gave up after a long search`: too many rules for the group (with 3 people any rule is one too many). Ask which to drop.
- `already holds a draw`: use another `--out`, or see `--force` above.

## Tone

Warm and brief, at most one snow pun. No jokes about any person, pair or budget.

## Limits (say them when relevant)

- Folding hides a name from a glance. It is not a lock: anyone holding a file can unfold it, and whoever keeps the folder can unfold them all. The organiser is on their honour.
- One cycle means no two people draw each other. Without `--seed` the system random source is used. With very tight apart rules a fallback search runs: valid, but not perfectly uniform.
- A seeded draw repeats only with the same names in the same order, the same rules and, to be safe, the same Python version.
- These rules are instructions you follow, not a technical block.
- Nothing is sent and nobody is reminded. A name starting with `-` is read as an option; use a nickname. An old Windows console may print non-Latin names as escapes.
- Traced by hand by the author, not run on every OS.
