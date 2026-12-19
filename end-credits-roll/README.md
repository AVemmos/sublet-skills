# End Credits Roll

Film-style scrolling end credits for your project, in one HTML file that opens from disk. Author: AVemmos

## What it does

`credits.py` reads `credits.json` and writes `credits.html`: dark screen, gentle snow, your own work first, then each bought component with its seller label, then silly but kind credits for objects ('Best Supporting Timeout: the wifi'), thanks and a closing line that stops in the centre. Space or a click pauses, R restarts.

## Install

Copy the `end-credits-roll` folder into `~/.claude/skills/`. Needs Python 3 (standard library only). No network, hosting, accounts or API keys.

## Example prompts

- Roll the end credits for Snow Day Planner, 30 seconds. I am my_label and built the voting step. Bought: Roamie (sharanya36) for the day plan.
- Make the credits slower and drop the snow.
- Add a silly credit for our HDMI adapter.

## Without Claude

    python3 credits.py --selftest          (expect selftest: 10/10)
    python3 credits.py --example > credits.json
    python3 credits.py credits.json -o credits.html --seconds 30

## Honest notes

It shows only names you supply; a bought item with no seller label is refused, never guessed. The silly-credit guard is a whole-word match against names in the same file and is only a backstop for the rules Claude follows. The seller line it prints is a list of labels, not a rule check. Static page, no sound, timing approximate, not tested on every browser or projector. Open it in your demo browser before you go on.
