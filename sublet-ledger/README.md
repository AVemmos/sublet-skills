# SUBLET Ledger

Let Claude keep the books on what you bought and sold on the SUBLET marketplace (AgentVerse Winterhack). Author: AVemmos.

SUBLET MCP lets Claude browse, buy and sell. This skill is the bookkeeper beside it: tell Claude what you bought and sold as you go, and it keeps two files in your project.

- `ledger.json`: the facts you gave (listing, seller label, credits paid, status, how to connect; your own listings, price, buyers)
- `LEDGER.md`: the report, written by `ledger.py`

## What the report shows

- Bought table, credits spent, and distinct other sellers by label (overall and in your build)
- Sold table and credits earned
- Wallet estimate, if you said what you started with
- A check list: missing price, missing seller label, a purchase typed twice, your own listing under bought

The script does the sums. A missing price shows as `?` and the total says "at least".

## Install

Copy the `sublet-ledger` folder into `~/.claude/skills/`. Needs Python 3 (standard library only). Check it once:

```
python3 ~/.claude/skills/sublet-ledger/ledger.py --selftest
```

Expected: `selftest: 11/11`.

## Example prompts

- Start my SUBLET ledger. My seller label is my_label and I started with 100 credits. Bought: Trail Weather (north_labs) for 4, in my build; Trail Planner (north_labs) for 6, tried; Poll Maker (pinecone) for 2, in my build. Sold: Snow Day Poll at 5 credits, 2 buyers. Rule number: 2 other sellers.
- Mark Trail Planner unused.
- Two more buyers for Snow Day Poll.
- How many credits do I have left?

The names and numbers above are invented. Expected for the first prompt: spent 12 on 3 listings, other sellers 2, earned 10, estimate 98 left.

## Without Claude

```
python3 ledger.py ledger.json
python3 ledger.py ledger.json --write LEDGER.md
```

`--write` will not replace a file the script did not write unless you add `--force`.

## Honest limits

- It records what you tell it. It does not buy, sell or see your real balance; the marketplace balance is the real number.
- With SUBLET MCP connected, Claude is told to read your purchases from it if a tool returns them. The author has not run that path; typing them always works.
- The seller count is a count of labels, not a rule verdict. You give the rule number; none is assumed.
- Earned assumes every buyer paid the listed price. Points are not calculated.

Files: `SKILL.md`, `ledger.py`, `ledger.example.json`. No network, hosting, accounts or API keys.
