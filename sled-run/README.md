# Sled Run

A small, kind Claude skill by AVemmos. It writes `sledrun.html`, a one-file browser game where a sled dodges snowdrifts labelled with your project's package names.

## What you get
- `sledrun.py` (Python 3.7+, standard library only, no network) reads package names and writes one HTML file.
- The game: three lanes, arrow keys or A/D, or tap a side. Score is metres travelled, with a rank from bunny slope to legend of the lodge.
- The course is seeded by your project name: same name, same course.
- `SKILL.md` so Claude runs the self-test, shows you the names first and hands you the file.

## Install
Copy the `sled-run` folder into `~/.claude/skills/`.

## Example prompts
- Make a sled run for my project Snow Day Planner.
- Sled run with these names: react, vite, zod.
- Give me a different course for the same project.

Without Claude:

    python3 sledrun.py --selftest
    python3 sledrun.py "Your Project"
    python3 sledrun.py "Your Project" --names "react,vite,zod"

## Where names come from
Top-level `requirements*.txt`, plus `[project] dependencies` and `[tool.poetry.dependencies]` in `pyproject.toml`. Names only; versions, URLs and hashes are dropped. Optional groups, setup.py, Pipfile and package.json are not read: pass those names with `--names`. First 40 distinct names, each cut at 16 characters. If none are found, six winter words stand in and the script says so.

## Honest limits
- Package names appear on screen. Check the `names:` line before you put it on a projector.
- Best score is kept in memory only; a reload clears it. No sound.
- `--selftest` (expect 12/12) checks the generator, not the game in a browser.
- The author traced the code by hand and has not played it on every browser or phone. Open it on your demo machine first.
- It is a toy. The score measures nothing about your project.

No hosting, accounts or API keys. Author: AVemmos
