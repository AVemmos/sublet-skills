# Demo Day Bingo

A small Claude skill by AVemmos. It writes `bingo.html`, a printable 5x5 bingo card of kind demo-day moments. Your team name picks the squares, so every team gets its own card and the same name always gives the same one. The centre square reads "You shipped".

## Install
Copy the `demo-day-bingo` folder into `~/.claude/skills/`. Needs Python 3 (standard library only). No network, accounts or API keys.

## Example prompts
- Make a demo day bingo card for my team Snow Day Planner
- Six bingo cards for our table, and add the square "Hot cocoa spotted"
- Show me the card in chat first

## Without Claude
```
python3 bingo.py --selftest
python3 bingo.py "Snow Day Planner" --cards 6 --out bingo.html
```
The selftest should end with 9/9. Open the file in a browser. Click a square to mark it; Ctrl/Cmd+P prints one card per page.

## Good to know
- Squares are moments, never people. Bingo means you clap for the team on stage when they finish.
- Marks are not saved; a reload clears them.
- There are 42 built-in squares, so cards overlap.
- Check print preview before making copies; it is not tested on every browser or printer.
