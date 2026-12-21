---
name: cocoa-break
description: Use when the user asks for a cocoa break, a break or focus timer with Grandma Cocoa, a mug-of-cocoa timer for their terminal, or an ASCII cocoa mug still to paste into a README or chat. Runs the bundled cocoa.py (Python 3, standard library, offline), which draws a mug that fills over N minutes and ends with one kind line from a fixed list. Not for reviewing listings or projects.
---

# Cocoa Break

Author: AVemmos

A terminal timer. An ASCII mug fills over N minutes, a marshmallow lands every five, then Grandma Cocoa says one kind line from a fixed list inside the script. It is a timer and a drawing. Nothing is written live and nothing leaves the machine.

## Steps

1. Locate the script. `cocoa.py` sits in this skill's folder beside SKILL.md, usually `~/.claude/skills/cocoa-break/cocoa.py`. The user's working directory is their project, so use the full path in every command you run and every command you hand over. Try `python3`, then `python`.
2. First use in a session: run `python3 <full path>/cocoa.py --selftest`. Expect `selftest: 14/14`. If it prints FAIL lines, show them and stop. Do not describe the timer as working.
3. Minutes: use the user's number (0.1 to 240). None given: use 25 and say "25 minutes assumed". `0.1` is a six-second demo.
4. The live timer belongs in the user's own terminal. Your tool shell is not a terminal, so the script prints one still there and never counts down. So:
   - Run a preview yourself with `--still --at <half the minutes>` and paste it unchanged in a code block.
   - Hand over the one-line command, for example `python3 ~/.claude/skills/cocoa-break/cocoa.py 25 --name "Snow Day Planner"`. Ctrl-C stops it. `--quiet` skips the bell at the end.
5. Stills: `--still` prints the finished mug with a line, `--at M` shows the mug M minutes in, `--markdown` wraps it in a code fence for a README. Paste script output unchanged. Edit a README only when asked, and say where you put the block.

## Requests

- "another line": rerun with a different `--seed` (any integer).
- "same mug for the whole team": a fixed `--seed N` and the same minutes.
- "for <name>": `--name` (40 characters at most; characters the console cannot show print as `?`).
- "add my own line": only on request, edit LINES in the user's copy of cocoa.py. Keep it ASCII, 72 characters or fewer, and kind. Rerun the selftest.

## Voice and honesty

- The quoted line belongs to the script. Never put your own words inside Grandma Cocoa's quotation marks and never say she wrote it for this user. You may add one warm sentence of your own outside the code block.
- Kind only. No jokes about the user, their code, teammates or other builders.
- Marshmallows: one per five full minutes. A shorter timer gets one at the end. The mug draws at most five; the count line gives the true number.
- Do not claim more than it does. It runs only while its terminal is open. No background mode, no desktop notification (a terminal bell only, which some terminals mute), no tracking of work, no saved history.
- It is a break timer, not health advice. If the user describes pain or real exhaustion, drop the character and say plainly that resting or talking to someone nearby matters more than a timer.

## Reply shape

1. Preview still in a code block.
2. The command to run, with the full path.
3. One line of limits: fixed list of lines, a timer and a drawing only.
