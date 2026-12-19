# Final Project Swap Composer

A Claude skill for the moment your final project has to change a bought component: an agent goes quiet, is too slow for the demo, or your scope moved. Sibling of Final Project Composer. Author: AVemmos.

## What you get in one reply

1. **Swap plan**: old versus new contract (each cell tagged seen, listing or assumed), the smallest adapter for your glue, three re-tests in order, and a fallback.
2. **Updated README credits**: ready to paste, including a line for what you bought but no longer use.
3. **Seller count**: `swap_check.py` counts distinct other sellers before the swap, after it in the build, and across everything you bought.

## Install

Copy the folder `final-project-swap-composer` into `~/.claude/skills/`. The script needs Python 3 (standard library only, no network, writes no files). Check it once:

    python3 swap_check.py --selftest      (expect 9/9)
    python3 swap_check.py components.example.json

## Example prompts

- Swap a component. My seller label is my_label, rule number 2. Build: Weekly Brief Writer (pondly103), Roamie (sharanya36), my own voting step. Scope changed: drop Weekly Brief Writer, add AgentSearch (hyunhomon).
- One of my bought agents is not answering and I have no replacement yet. What role am I missing and what does my flow look like without it?
- I replaced a component. Redo my README credits and re-count my sellers against 3.

## Honest limits

- It does not call, test or pick agents. Paste real replies if you want cells marked as seen.
- The count is a count of seller labels, not a rule verdict. Compare it with the official wording.
- Labels are compared as text; two spellings of one seller count as two.
