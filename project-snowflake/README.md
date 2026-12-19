# Project Snowflake

Your project name, grown into its own six-fold SVG snowflake. The same name gives the same flake every time, so any teammate can regenerate it. A small fun skill by AVemmos.

Terminal Snow Globe (same author) is ASCII for terminals and code fences. This one is a scalable SVG image for READMEs, slides and web pages.

## Install

Copy the `project-snowflake` folder into `~/.claude/skills/`. It needs Python 3 (standard library only). No network, hosting, accounts or API keys.

## Example prompts

- Make a snowflake for my project Snow Day Planner and give me the README line
- Snowflake for my title slide, white on dark navy, big
- Put our snowflake under the README heading, with the name printed under it

## Without Claude

```
python3 snowflake.py --selftest
python3 snowflake.py "Snow Day Planner"
python3 snowflake.py "Snow Day Planner" --size 800 --bg "#0b1d33" --color white --label --out snowflake-title.svg
```

The selftest should print `selftest: 11/11`. A normal run writes `snowflake.svg` in the current folder and prints an 8-character fingerprint, the shape facts (branch pairs, centre, tips, spikes) and one line to paste into README.md.

Other flags: `--stroke 5` sets the line width (0.5 to 12), `--out -` prints the SVG instead of writing a file, and `--force` replaces a file the script did not make. If the name starts with a dash, put `--` before it.

## Honest notes

- Overwriting: the script regenerates its own flakes freely. It refuses to replace any other existing file unless you add `--force`. It touches nothing else.
- Small sizes: under about 120px wide the lines are thickened to stay near 1.5px. At real tab-icon size (16 to 32px) the branches merge into a simple six-pointed star, so look at it at the real size before using it as a favicon.
- Case and extra spaces are ignored, so `snow day planner` and `Snow Day Planner` share a flake.
- Shapes come from a large but finite set. An identical twin for a different name is wildly unlikely, but two flakes can look alike at a glance. Compare fingerprints to be sure.
- The output is SVG only. For a PNG, open the SVG in a browser and take a screenshot.
- `--label` shortens long names. Emoji may overflow, and the font depends on the viewer.
- Claude edits your README only if you ask and never commits.
- The selftest checks the drawing logic, not your viewer. Open the file where you will show it.
