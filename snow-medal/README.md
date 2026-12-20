# Snow Medal

A printable one-page certificate for your team, with facts counted from your own git log. A Claude skill with one small offline script. Author: AVemmos.

## What it does

`medal.py` makes one read-only call, `git log --format=%aI` (dates only), counts the commits, finds the first and last, and writes `certificate.html`:

- team and project name
- one true sentence: who shipped N commits between X and Y
- a six-fold snowflake seal grown from the two names (same names, same seal)
- one made-up honour for an object, such as the Order of the Patient Terminal
- fine print: no rank, no prize, no claim about results

Claude pastes the script's two output lines and adds a citation of at most 40 words to read aloud.

## Install

Copy the `snow-medal` folder into `~/.claude/skills/`. Needs Python 3.7+ and git. No network, hosting, accounts or API keys.

## Example prompts

- Make a snow medal for team Snow Day Crew, project Snow Day Planner
- Snow medal for us, save it as docs/medal.html
- No git here. Make a snow medal from this log: (paste the output of git log --format=%aI)

## Without Claude

    python3 medal.py --selftest        (expect selftest: 10/10)
    python3 medal.py --team "Snow Day Crew" --project "Snow Day Planner"

## Honest notes

- Counts commits reachable from the current branch, merge commits included. Squashed or shallow history shows less.
- Times are author times as each commit recorded them, in that commit's own timezone.
- A pasted log is trusted as given and is labelled as pasted in the script's output line.
- 12 honours exist, so two teams can share one. The seal fingerprint tells flakes apart.
- Long names wrap. Check print preview (landscape, 100% scale).
- It will not overwrite a file it did not make unless you add --force.
- Not tested on every browser or printer. Traced by hand by the author: run the selftest first.
