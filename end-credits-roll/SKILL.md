---
name: end-credits-roll
description: Writes credits.html, a film-style scrolling end-credits page (dark screen, gentle snow, Space pauses) for a hackathon or demo project. Use when the user asks for end credits, a credits roll, closing credits or a movie-style ending to a demo that credits their own work and the sellers of components they bought. Not for README credit sections, videos or slide decks.
---

# End Credits Roll

Author: AVemmos. One script, `credits.py` (Python 3 standard library, no network), in this skill's folder. It turns a small JSON file into one self-contained `credits.html` that opens from disk.

## Steps

1. Collect, from the user's message, their README or a pasted plan:
   - project name (required), optional tagline and closing line
   - own work: role + name or seller label, as the user wants it shown
   - bought components: listing name + seller label + a short role
   - optional thanks lines; roll length in seconds (default 45; 20 to 30 suits a demo slot)
2. Never invent or guess a seller label, a teammate or a component. If a bought item has no seller label, ask once; if still unknown, leave it out and say so. The script refuses a bought item without a seller. Do not fill labels from memory of the marketplace.
3. Write `credits.json` in the user's project folder (format: `python3 credits.py --example`). Keys: `project`, `tagline`, `own` [{role, name}], `bought` [{name, seller, role}], `silly` [{role, name}], `thanks` [strings], `closing`.
4. First use: `python3 <skill folder>/credits.py --selftest` (expect `selftest: 10/10`). If `python3` is missing, try `python`.
5. Run: `python3 <skill folder>/credits.py credits.json -o credits.html --seconds 30`
6. Report: the file path, the keys (Space or click pauses, R restarts), the `Sellers credited` line the script printed, and ask the user to check each label against its listing and open the file once in the demo browser.

## Silly credits

The roll order is fixed: own work, bought components, then 'Also starring'. The script adds 3 built-in silly credits about objects, picked by project name (same name, same picks). You may add up to 3 in `silly` that fit this project, e.g. role 'Best Supporting Timeout', name 'the wifi'.

Rules for any silly credit you write:
- About things only: wifi, coffee, the projector, a rubber duck, a config file.
- Never a person, team, seller, listing, judge or organiser, and never a joke about someone's code or a failure with an owner. If asked for one, decline in one line and offer to credit that person properly in `own` or `thanks`.
- No invented facts: no awards, user numbers or sponsors.

The script rejects a silly credit that contains an own name, seller label or listing name from the same file (whole-word match). That is a backstop; the rules above are yours to follow. If it rejects a harmless line (an own name like 'the team' appears in it), rephrase the line.

## Requests

| User says | Do |
| --- | --- |
| slower / longer / shorter | `--seconds N` (10 to 600) |
| no snow | `--no-snow` |
| no jokes / more jokes | `--silly 0` / `--silly 5` |
| change wording or order within a section | edit `credits.json`, rerun |
| file exists | the script will not overwrite an HTML file it did not make; pick another `-o` or confirm `--force` |

## Honest limits

- Static page: it shows only what is in `credits.json` and calls nothing.
- The seller line is a list of labels, not a rule check.
- Duration is approximate; a hidden tab pauses the roll. With 'reduce motion' on, the page shows the credits as a still list.
- Not tested on every browser or projector. No sound.
