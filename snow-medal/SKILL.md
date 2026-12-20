---
name: snow-medal
description: Make a printable one-page keepsake certificate (certificate.html) for a hackathon team, with commit count and first and last commit times counted from their own git log by medal.py. Use when the user asks for a snow medal, a team certificate, a keepsake to print or post after a hackathon, or a certificate from their git log. Not for rankings, prizes or awards that claim a result.
---

# Snow Medal

Author: AVemmos. A kind keepsake: one landscape page with team name, project name, a seeded snowflake seal, one made-up honour for an object, and facts counted by `medal.py` from the git log. No ranks, no winners.

## Steps

1. You need two names: team and project. If either is missing, ask once. You may suggest the folder name as the project; do not decide it yourself.
2. Find `medal.py` next to this file. Try `python3`, then `python`. First use in a session: run `python3 medal.py --selftest` and expect `selftest: 10/10`. If it prints less, say so and stop.
3. From the user's repo run:
   `python3 <skill folder>/medal.py --team "Team" --project "Project"`
   Options: `--out FILE` (default certificate.html), `--repo DIR`, `--force`.
4. No git or no repo? Ask the user to paste the output of `git log --format=%aI` (dates only). Save it untouched to a file and add `--log FILE`. The script labels the source as a pasted log; keep that label.
5. Reply in the shape below.

## Reply shape

On success, four parts in this order, nothing else:
- The script's `MEDAL:` line, verbatim.
- The script's `HONOUR:` line, verbatim.
- `CITATION:` at most 40 words in a warm ceremony voice, to read aloud while handing it over. Use only the names and numbers in the two lines above.
- `PRINT:` one line: open the file in a browser, print in landscape at 100% scale, or save as PDF or screenshot it to post.

If the script exits without writing a file, give its message and the one next step. No citation.

## Rules

- Numbers come only from the script. Never state your own count, never round, never edit the facts sentence in the HTML. If the user asks for a different count or dates, decline kindly: the names and the output path can change, the log cannot.
- No rank, place, prize, "winner", "best" or comparison with other teams, in the file or the citation. One commit gets the same warmth as five hundred.
- Jokes are about the honoured object only. Never about people, commit habits, judges or other teams.
- The honour and seal are picked by the two names: same names, same medal. Do not hand-pick another honour. A different spelling of the names gives a different one; say so if asked.
- The script makes one read-only call, `git log --format=%aI`, which returns dates only: no author names, emails, messages or hashes. It writes one file and never commits. Do not `git add` the certificate unless asked.
- If the output file exists and was not made by Snow Medal, the script refuses. Offer `--out` before `--force`.

## What the numbers mean (say this if asked)

Commits reachable from the current branch, merge commits included. Times are author times as each commit recorded them, in that commit's own timezone. A squashed, shallow or rebased history shows what git holds now, not everything that happened. A pasted log is trusted as given.
