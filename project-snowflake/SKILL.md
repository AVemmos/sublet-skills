---
name: project-snowflake
description: Generate a deterministic six-fold SVG snowflake from a project name with the bundled offline script snowflake.py. Use when the user asks for a snowflake, or wants a small badge, emblem or header image for a README or title slide during a winter hackathon and has no logo. Not for photos, raster logos, AI-generated images or ASCII art.
---

# Project Snowflake

Grow one SVG snowflake from a project name. The same name always gives the same flake, so any teammate can regenerate it. Author: AVemmos.

## Steps

1. **Name.** Use the name the user gave. If none, take the first H1 of README.md, else the folder name, and say which you used. Any short text works (a team name, a component). If the name starts with a dash, put `--` before it.
2. **Check once.** In this skill folder run `python3 snowflake.py --selftest` (try `python` if `python3` is missing). Expect `selftest: 11/11`. If not, show the FAIL lines and stop.
3. **Look before writing.** Check whether the output file (default `snowflake.svg`) already exists in the user's project folder. A flake this skill made has `Project Snowflake` in its `<desc>` and may be regenerated. Anything else is the user's file: ask first, or pick a free name such as `snowflake-2.svg`. The script also refuses to replace a file it did not make. Pass `--force` only after the user says to replace that file.
4. **Grow it.** From the project folder run `python3 <skill folder>/snowflake.py "Project Name"`. It writes the SVG and prints a fingerprint, the shape facts and a README line.
5. **Report.** Give the file path, the fingerprint and the README line in a code block. Edit README.md only if the user asks; then put the line directly under the first H1 and show what changed. Never commit or push.
6. **Flake reading.** Add one or two sentences headed `Flake reading (for fun)`, built only from the printed shape facts and the table below. Keep it kind and about the project, never about people. The hash knows nothing about the code, so claim nothing real.

## Options

| Ask | Flags |
|---|---|
| Title slide | `--size 800 --bg "#0b1d33" --color white --out snowflake-title.svg` |
| Name under the flake | `--label` |
| Small icon | `--size 64 --bg "#0b1d33" --color white --out snowflake-favicon.svg` |
| Thicker or thinner lines | `--stroke 5` (0.5 to 12, in a 200-unit frame) |
| Print instead of writing a file | `--out -` |
| Another colour | `--color "#ffffff"` (hex or a plain colour name) |

Default: transparent background and an icy blue chosen by the hash, readable on light and dark pages.

## Flake reading table

| Fact | Reading idea |
|---|---|
| 2 branch pairs | minimalist, ships the MVP |
| 3 branch pairs | balanced, nothing wasted |
| 4 branch pairs | ambitious, feature-rich |
| open centre | open to pull requests |
| hexagon centre | a solid core |
| double-hexagon centre | belt and braces |
| hexagon centre with a dot | one clear idea in the middle |
| plain, dot, diamond, forked tips | no frills, polished, a little fancy, already branching into v2 |
| spikes between arms | side quests (dotted: finished side quests) |

## Rules

- Do not hand-edit the SVG shape. If you do, the name no longer regenerates it. Change the look with flags only.
- If the user wants a different shape, say the shape belongs to the name and offer a variant input such as "Name v2" or the team name. Say that this is a different input.
- Do not promise uniqueness. Say: an identical twin for another name is possible in principle but wildly unlikely, and two flakes can look alike at a glance. The fingerprint tells them apart.
- The script writes SVG only. For a PNG, suggest opening the SVG in a browser and taking a screenshot, or importing the SVG into the slide tool.

## Limits

- Small sizes: under about 120px wide the script thickens the lines to keep them near 1.5px. At real tab-icon size (16 to 32px) the branches merge into a simple six-pointed star. A solid `--bg` and a strong `--color` help. Tell the user to look at it at the real size.
- Case and extra spaces are ignored: `snow day planner` and `Snow Day Planner` share a flake.
- `--label` shortens names over 48 characters. Emoji and wide characters may overflow, and the font depends on the viewer.
- The README line assumes the SVG sits next to README.md. Adjust `src` if it lives elsewhere.
- The selftest checks the drawing logic, not the viewer. Open the file where it will be shown.
