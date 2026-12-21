# Cocoa Break

A terminal timer where an ASCII mug of cocoa fills while you work. A marshmallow lands every five minutes. When the mug is full, Grandma Cocoa says one kind line, such as "Stand up, dear. The bug will wait."

A small offline Claude skill by AVemmos. One script, Python 3 standard library, no network, writes no files.

## Install

Copy the `cocoa-break` folder into `~/.claude/skills/`. Needs Python 3. No hosting, accounts or API keys.

## Ask Claude

- Start a 25 minute cocoa break for Snow Day Planner
- Show me a cocoa mug still for my README, 12 minutes in
- Another line from Grandma Cocoa
- A six-second cocoa break to open my demo

Claude shows a preview still and hands you the command. The live timer runs in your own terminal.

## Or run it yourself

```
python3 ~/.claude/skills/cocoa-break/cocoa.py 25 --name "Snow Day Planner"
python3 ~/.claude/skills/cocoa-break/cocoa.py 25 --still --at 12.5
python3 ~/.claude/skills/cocoa-break/cocoa.py --still --markdown --seed 3
python3 ~/.claude/skills/cocoa-break/cocoa.py 0.1
python3 ~/.claude/skills/cocoa-break/cocoa.py --selftest
```

The selftest should print `selftest: 14/14`. Ctrl-C stops a timer. `--quiet` skips the bell.

Example still (25 minutes, 12.5 in):

```
  .----------------.
  |                |
  |                |--.
  |                |  |
  |                |  |
  |~~~~~[]~[]~~~~~~|--'
  |################|
  |################|
  |################|
  '----------------'
 \__________________/

12:30 of 25:00 | mug 50% | marshmallows 2
Still pouring. Keep going, dear.
```

## Honest limits

- A timer and a drawing only. The lines come from a fixed list of 16 in the script. They are not written live and they review nothing.
- It runs only while its terminal is open. No background mode, no desktop notification, no history. Some terminals mute the bell.
- One marshmallow per five full minutes. A shorter timer gets one at the end. The mug draws at most five; the count line gives the true number.
- The live timer wants a terminal of about 72 x 20 characters. Very old Windows consoles may show escape codes; use `--still` there. Name characters your console cannot show print as `?`.
- The selftest checks the drawing logic, not your terminal. Traced by hand by the author, not run on every OS.
