# Terminal Snow Globe

Your project name on the plaque of an ASCII snow globe. Animated in the terminal, or one still frame to paste into a README. Author: AVemmos.

```text
         .-~~~~~~~~~~~~-.
      .-'   *        .   '-.
    .'  .        +       *  '.
   /        *         .       \
  |   +         *          .   |
  |        .   /^\    *        |
  |  *        /^o^\        +   |
  |      .   /^^^o^\   .       |
   \   +       |_|        *   /
    '-.:.::.:.::.:.::.:.::..-'
    .------------------------.
    |        Snow Day        |
    '------------------------'
```

Illustrative frame. Flake positions depend on the name and seed.

## Install

Copy the `terminal-snow-globe` folder into `~/.claude/skills/`. Needs Python 3 and nothing else: no packages, network, accounts or keys. The script writes no files.

Check it first (use `python` or `py -3` if you have no `python3`):

```
python3 ~/.claude/skills/terminal-snow-globe/snowglobe.py --selftest
```

Expected last line: `selftest: 8/8`.

## Example prompts

- Make a snow globe for my project Snow Day Planner
- Give me a snow globe still for the top of my README
- Make it a blizzard, with a cabin instead of the tree
- Swap the tree for a penguin

## Without Claude

```
python3 snowglobe.py "Snow Day Planner"                 # animate, Ctrl-C to stop
python3 snowglobe.py "Snow Day Planner" --seconds 5     # demo opener
python3 snowglobe.py "Snow Day Planner" --still         # one plain frame
python3 snowglobe.py "Snow Day Planner" --markdown      # frame in a code fence
python3 snowglobe.py Igloo --scene snowman --flakes 60  # other scene, more snow
```

Other flags: `--chars`, `--seed`, `--fps`, `--no-color`.

## Honest limits

- The globe is a fixed 34 x 13 characters; the animation needs a terminal of about 36 x 15.
- Emoji and other wide characters in the name can push the plaque out of line.
- Very old Windows consoles may show colour codes as text; use `--still` there.
- Claude's shell is not interactive, so Claude shows stills and gives you the command for the animation.
- The selftest checks the drawing logic, not your terminal.
