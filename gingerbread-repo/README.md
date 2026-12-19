# Gingerbread Repo

A fun Claude skill: your project's folder tree drawn as an ASCII gingerbread house. The biggest folder is the roof, your tests are the foundation (or marshmallow stilts), and your README is the front door. Author: AVemmos.

## Install

Copy the `gingerbread-repo` folder into `~/.claude/skills/`. Needs Python 3.6+ (standard library only). No network, accounts or API keys.

## Example prompts

- Bake my repo into a gingerbread house
- Gingerbread house for this project, README version
- Use docs as the roof and call it Snow Day Planner
- Add the house under my README title

## Without Claude

```
python3 gingerbread.py --selftest      (expect: 12/12 checks passed)
python3 gingerbread.py . --name "Snow Day Planner"
python3 gingerbread.py . --markdown --no-legend
```

## Example output

```text
               ()
              .''.
            .'    '.
          .'  o  o  '.
        .'            '.
      .'   o  o  o  o   '.
    .'        src/        '.
  .'        40 files        '.
.'   o  o  o  o  o  o  o  o   '.
'~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~'
  |  .--.  README.md   .--.  |
  |  |++|  .--------.  |++|  |
  |  '--'  |        |  '--'  |
  |        |      o |        |
  |  o  o  |        |  o  o  |
  +--------------------------+
[###### tests/ 12 files #######]
======= Snow Day Planner =======

Roof: src/ (40 files), your biggest folder, keeping the snow off.
Front door: README.md, where every guest comes in.
Foundation: tests/ (12 files), baked firm.
Gumdrops: docs/.
Sprinkles: 2 loose files at the top level.
```

## Honest notes

- Read-only: it lists names and counts files. It never opens a file, writes nothing and follows no symlinks.
- Hidden entries and vendor folders (node_modules, venv, dist, build and similar) are skipped. Counts stop at 5000 files per folder.
- It sees tests only at the top level. Stilts do not mean your project is untested, and a foundation does not mean tests pass.
- Fixed 32 columns of ASCII. Emoji or CJK characters in names can push a line out; pass a plain `--name`.
- A value starting with a dash needs the equals form: `--name=-40C`.
