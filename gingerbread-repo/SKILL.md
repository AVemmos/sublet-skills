---
name: gingerbread-repo
description: Draws a project's top-level folder structure as a labelled ASCII gingerbread house (biggest folder = roof, tests = foundation or marshmallow stilts, README = front door) with the bundled read-only gingerbread.py. Use when the user asks for a gingerbread house or gingerbread repo, festive or holiday ASCII art of their own repo or folder tree, or a quick winter decoration for a README or terminal demo built from their project structure.
---

# Gingerbread Repo

A fun skill by AVemmos. It bakes the user's project folder into a small labelled ASCII gingerbread house. Kind by design: every repo gets a charming house.

## Parts of the house

| Part | Comes from |
|---|---|
| Roof | top-level folder with the most files (test folders excluded), or `--roof NAME` |
| Front door | top-level file whose name starts with README; none = open doorway with a welcome sign |
| Foundation | top-level folder `test`, `tests`, `__tests__`, `spec`, `specs` or `e2e`; else top-level test files (`test_*`, `*_test.*`, `*.test.*`, `*.spec.*`); none = marshmallow stilts |
| Gumdrops, sprinkles | other folders and loose files (in the legend) |
| Baking tray | project name |

## Steps

1. The script is `gingerbread.py` in this skill's folder (usually `~/.claude/skills/gingerbread-repo/`). Use `python3`, or `python` if that is missing. On first use run it with `--selftest` and expect `12/12 checks passed`; if not, show the FAIL lines and stop.
2. Target the project folder the user means (default: current directory). If that is a home directory or a filesystem root, ask before running.
3. Run `python3 <skill folder>/gingerbread.py <folder>`. Pass `--name "Project Name"` when the user gave a name, or when the folder name makes a poor title (over 24 characters, or something like `team-42-final-v3`): choose a short readable one and say so. Long names are shortened with `..`, never rejected.
4. Show stdout exactly as printed, in a code block. Never redraw or re-space the house by hand; change it only through flags.
5. Add one baker's note: at most 25 words, warm, about the project only, based on the legend. No jokes about people, teammates or code quality. Stilts are a charming feature, not a failing.
6. README version: add `--markdown` (code fence plus bulleted legend; `--no-legend` for the house alone). The script writes nothing. Edit README.md only if the user asks, at the place they say (default: under the title), show what you added, and never commit.

## Flags

`--name TEXT` (tray label), `--roof FOLDER` (choose the roof), `--markdown`, `--no-legend`, `--selftest`. A value that starts with a dash needs the equals form: `--name=-40C`, `--roof=-drafts`. The user can run the same command without Claude.

## Honest limits (say so when relevant)

- Names only: it never opens a file, writes nothing and uses no network. Hidden entries are skipped, as are node_modules, vendor, venv, env, virtualenv, __pycache__, dist, build, target, out, coverage, bower_components and site-packages. Symlinked folders are not followed; they count as loose files.
- Counts stop at 5000 files per folder (`5000+ files`).
- It sees tests only at the top level. Stilts mean no top-level tests folder or test files, not that the project is untested, and a foundation says nothing about tests passing. Never claim either.
- 32 columns of plain ASCII. Emoji or CJK characters in names can push a line out of true: suggest `--name` with plain text.
- If `--roof` names a folder that is not there, the legend says so and the biggest folder is used.

## No Python or no file access

Ask the user to paste their top-level listing (`ls -p`). Draw the house by hand, copying the layout of the example in README.md, and say it is hand-piped so alignment may wobble. Use only the names they pasted.
