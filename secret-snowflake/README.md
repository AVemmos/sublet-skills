# Secret Snowflake

Offline gift-swap draw for a team or friend group. Author: AVemmos.

`swap.py` draws one cycle (nobody gets themselves, no two people draw each other), keeps chosen pairs apart, and writes one file per person with the match folded. No match is printed, so the organiser can play too. SKILL.md tells Claude never to open, decode or read out anyone's file.

## Install

Copy the `secret-snowflake` folder into `~/.claude/skills/`. Needs Python 3.7+. No network, accounts or API keys.

## Example prompts

- Run a secret snowflake for Ana, Ben, Cy, Dee and Eli. Keep Ana and Ben apart. Note: budget 10, swap on Friday.
- Draw names for our team gift swap, repeatable with seed cocoa.
- I'm Dee. How do I open my own file?

## Without Claude

    python3 swap.py --selftest        (expect SELFTEST 15/15)
    python3 swap.py Ana Ben Cy Dee Eli --apart Ana:Ben --note "Budget 10"
    python3 swap.py --open secret-snowflake/for-dee.txt

## Honest notes

- Folding (ROT13, or base64 for names with digits or non-ASCII characters) hides a name from a glance. It is not a lock: whoever keeps the folder can unfold every file.
- `--seed` makes the draw repeatable, so anyone with the seed and the name list can redo it. Leave it off for a real swap.
- A second draw into the same folder is refused unless you pass `--force`, which deletes the old `for-*.txt` files there.
- Nothing is sent to anyone. Traced by hand by the author, not run on every OS: run the selftest first.
