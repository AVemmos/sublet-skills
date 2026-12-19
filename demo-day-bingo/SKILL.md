---
name: demo-day-bingo
description: Makes a printable 5x5 Demo Day Bingo card as one self-contained HTML file, seeded by a team or project name, with squares that are kind shared hackathon-demo moments. Use when the user asks for demo day bingo, hackathon bingo, a bingo card for watching demos or pitches, or a harmless audience game for demo day. Not for number bingo, bingo callers, or cards about specific people.
---

# Demo Day Bingo

Author: AVemmos. Makes `bingo.html`, a 5x5 card of gentle demo-day moments. The team name picks and orders the squares, so the same name always gives the same card and each team gets its own. The centre square reads "You shipped".

## Steps
1. Find `bingo.py` in this skill folder. Use `python3`, or `python` if that is missing. The first time, run `python3 bingo.py --selftest`; it must end with `9/9`. If it does not, stop and show the output.
2. Get the team or project name. If the user gave none, ask once, or use the repo folder name and say that you did.
3. Write the card into the user's current folder:
   `python3 bingo.py "Snow Day Planner" --out bingo.html`
   - For a table of people, `--cards 6` puts six different cards in one file, one per printed page (max 30).
   - If the name starts with a dash, write `--name=-Minus` instead of the positional name.
   - Exit code 1 with "Not overwriting" means a file of that name exists that this script did not make. Choose another `--out`. Use `--force` only if the user says so.
4. Show it in chat: run the same command with `--text` (it writes nothing) and render the five rows as a markdown table, centre square in bold.
5. Reply with the file path, the fingerprint of each card (for example `#ab12cd34`, so two people can confirm they hold the same card), the table, "open it in a browser, click to mark, Ctrl/Cmd+P to print", and the etiquette line below.

## Custom squares
Up to 6, each 3 to 36 characters: `--extra "Hot cocoa spotted"` (repeat the flag). Extras appear on every card. Check each one before you pass it:
- It is a moment anyone could cause, pleasant or neutral.
- It names no person, team, seller, listing, company or product.
- It is not about a failure, a mistake, nerves, an accent, looks or skill.

If a square fails, do not pass it. Offer a kind rewrite and say why ("demo crashes" becomes "A fix made live gets applause"). Do not edit the built-in list to get around this.

## Etiquette (always include one line)
Mark quietly. Five in a row means you clap for whoever is on stage when they finish. Nobody shouts over a demo.

## Honest limits (say them when relevant)
- Marks live in the open page only. A reload clears them, and prints come out unmarked, ready for pens.
- There are 42 built-in squares, so two cards share many squares in different places.
- No caller, scores or prizes. The script does not watch demos or use the network, and it writes only the `--out` file.
- The check on custom squares is your judgement, not code.
- Not tested on every browser or printer. Open the file and check print preview before copying it for a room.
