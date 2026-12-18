---
name: terminal-snow-globe
description: Draws the user's project name in an animated ASCII snow globe in the terminal, or prints one still frame for a README, using the bundled snowglobe.py (Python standard library, offline). Use when the user asks for a snow globe, a festive or wintry terminal touch, an ASCII banner for a demo opener or README, or wants the globe scene restyled (tree, cabin, snowman or a custom sprite).
---

# Terminal Snow Globe

Author: AVemmos.

Puts a project name on the plaque of an ASCII snow globe: animated in a terminal, or one still frame for a README. All drawing comes from `snowglobe.py` in this skill's folder (Python 3 standard library, no network, the script writes no files).

## Run it

1. Path: `snowglobe.py` sits next to this SKILL.md, usually `~/.claude/skills/terminal-snow-globe/snowglobe.py`. Run it from there. Do not copy it into the user's repo unless they ask.
2. Python: try `python3`, then `python`, then `py -3` on Windows.
3. First use in a session: `python3 <path>/snowglobe.py --selftest`. Expected last line: `selftest: 8/8`. If any line says FAIL, tell the user which one and do not present the output as working.
4. Name: use the name the user gave. Otherwise take the README title or the folder name and say which you used. Names over 40 characters are cut with `...`.

## Still or animated

- Your shell tool is not an interactive terminal. The script notices this and prints one still frame, so never claim to have shown the animation.
- Animated: give the user this to run in their own terminal: `python3 <path>/snowglobe.py "Project Name"`. Ctrl-C stops it. `--seconds 5` stops by itself, which suits a demo opener.
- Still: run with `--still` and show the output in a code block exactly as printed. Never redraw or touch up the art by hand; change flags and rerun.
- README: run with `--markdown` (adds a `text` code fence). Insert it into the README only when the user asked for that, under the title unless they name a place. Create no other files.

## Flags

| Flag | Effect |
|---|---|
| `--scene tree\|cabin\|snowman` | what stands inside (default tree) |
| `--flakes N` | amount of snow, 0-80 (default 22) |
| `--chars "*.+"` | snowflake characters, single-width only |
| `--seed N` | repeatable snowfall; by default the seed comes from the name, so each name has its own |
| `--seconds S`, `--fps F` | run time (0 = until Ctrl-C) and speed (1-30, default 8) |
| `--no-color` | plain animation; `NO_COLOR` is respected too. Stills never contain colour codes |

A name that starts with a dash needs `--` before it.

## Restyle on request

- Moods map to flags: blizzard = `--flakes 80 --fps 14`; calm night = `--flakes 8 --fps 4`; a different snowfall = another `--seed`.
- New scene (penguin, rocket, team mascot): add one entry to `SCENES` in snowglobe.py, for example `"penguin": (97, art("row1", "row2"))`. Rules: ASCII only, every row the same length, at most 7 rows and 16 columns, write `%` where a backslash is wanted, the last row stands on the snow. The number is an ANSI colour (31 red, 32 green, 33 yellow, 34 blue, 35 magenta, 36 cyan, 97 white).
- Where to edit: the skill's copy is shared by all projects. If the user wants the scene to live in their repo, ask first, copy snowglobe.py there and edit that copy.
- After any edit run `--selftest`, then `--still --scene <name>`, and show the result.
- The globe's size and shape are fixed (the `SHAPE` table). If asked for a bigger globe, say so instead of hand-drawing one.

## Tone

One short warm line with the globe is welcome ("Give it a shake."). No jokes at anyone's expense.

## Limits to mention when relevant

- The frame is 34 columns by 13 lines (wider for long names). The animation needs a terminal of about 36 x 15 and redraws badly in a smaller one.
- Emoji, CJK and other wide characters in the name or `--chars` can push the plaque or glass out of line.
- Very old Windows consoles may print colour codes as text; use `--still` there.
- The selftest checks the drawing logic, not the user's terminal.
