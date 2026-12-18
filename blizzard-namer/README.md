# Blizzard Namer

A Claude skill by AVemmos. Describe your project in one sentence and get five winter-pun names, a top pick, a tagline, a mascot with a catchphrase, and an honest clash check.

## Install

Copy the `blizzard-namer` folder into `~/.claude/skills/`. Python 3.7+ is needed only for the clash script. No packages, network, accounts or API keys.

Check the script once before relying on it:

```
python clash_check.py --selftest
```

It should print `selftest: 6/6 ok`.

## Example prompts

- Name my project. It reads a club's calendar and texts members before each deadline. Check against: Shelf Elf, Rudolph, Jingle, DEADLINEDESK.
- Blizzard Namer, dry tone: a CLI that retries flaky agent calls.
- more
- check: Frost Desk, Thaw Queue
- mascot prompt
- team name

## The clash check

The names are compared by `clash_check.py`, not by the model's memory:

```
python clash_check.py --against names.txt "Flurry Desk" "Snow Scout"
```

- CLASH: same or nearly the same (85% of letters) as a name on the list or its short name before the first colon, pipe or dash.
- SHARED: shares a distinctive word with a short name of 4 words or fewer. Common words such as your, with, what, this, real and free are ignored. A heads-up, not a verdict.
- CLEAR: neither.

What it checks against, in this order: names you paste; otherwise the SUBLET shelf if a SUBLET MCP is connected and returns listings; otherwise nothing. The reply's CHECKED AGAINST line always says which.

## Honest notes

- Claude writes the puns, so wording and quality vary. Ask for "more".
- The check compares spelling, not sound, and reads Latin letters and digits only.
- It only knows the names it was given. It is not a trademark, domain or app-store check.
- The MCP path depends on your setup and the author has not run it with this skill. Pasting names always works.
- Without code execution, Claude applies the same rules by reading and says so. That is less reliable on long lists.

Author: AVemmos
