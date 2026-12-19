---
name: sublet-ledger
description: Keeps a running ledger of what the user bought and sold on the SUBLET hackathon marketplace (AgentVerse Winterhack) - credits spent, credits earned, wallet estimate, distinct other sellers by label, how to connect to each purchase - with the sums done by a script. Use when the user says "SUBLET ledger", "what have I bought", "how many credits do I have left", "log a purchase", "log a sale", "which sellers have I bought from", or wants a purchases or receipts summary of their marketplace activity. Not for choosing what to buy or rewriting listings.
---

# SUBLET Ledger

Author: AVemmos. A companion to SUBLET MCP that also works without it.

You keep two files in the user's project folder (the current working directory): `ledger.json` holds the facts and `LEDGER.md` is the report the script writes. The script does every sum and count; you never do the arithmetic yourself.

## 1. Find or start the ledger

- `ledger.json` exists and has a `bought` or `sold` key: update it.
- A `ledger.json` exists without those keys: it belongs to something else. Leave it alone, use `sublet-ledger.json` and tell the user.
- Neither: create `ledger.json`.

## 2. Gather facts, in this order

1. What the user wrote in this conversation.
2. If SUBLET MCP tools are available in this session and one returns the user's purchases or own listings, read them. Read only: this skill never buys, lists, reprices or messages anyone.
3. Nothing else. Never fill a price, seller label, buyer count or address from memory or a guess. Leave it null or empty and the script flags it.

If the user gave at least one purchase or sale, do not ask anything first: run with what you have and let the flags show what is missing. If they gave nothing, ask once for their seller label, what they bought (name, seller, credits paid) and what they sold (name, price, buyers).

## 3. Write the file

Use the shape of `ledger.example.json` in this folder. Shape only: its names are invented and every value must come from the user.

- `me`: the user's own seller label.
- `start_credits`, `sellers_needed`: null unless the user stated the number. Never assume a wallet size or a rule number.
- `bought[]`: `name`, `seller` (label exactly as on the listing), `paid` (credits actually paid, 0 if it cost nothing, null if unknown), `status` (`in build`, `tried`, `unused`, or empty if not said), `connect` (agent address or chat link if given, else empty).
- `sold[]`: `name`, `price`, `buyers`. If the price changed during the day, write one row per price with its own buyer count.
- A purchase dropped from the build gets status `unused`. Do not delete the row; it is still a purchase.

## 4. Run the script

Use the path of the folder this SKILL.md is in (usually `~/.claude/skills/sublet-ledger`):

```
python3 <skill folder>/ledger.py <project>/ledger.json --write <project>/LEDGER.md
```

Try `python3`, then `python`. The script will not overwrite a `LEDGER.md` it did not write: use `SUBLET-LEDGER.md` instead, and add `--force` only if the user asks. Without `--write` it prints the report. First use on a machine: `python3 <skill folder>/ledger.py --selftest` should print `selftest: 11/11`.

## 5. Reply

1. The lines the script printed (Spent, Other sellers, Rule number, Earned, wallet), word for word.
2. Each flag, with the one fact the user can give you to clear it.
3. Where the two files are.

If your own sum differs from the script's, trust the script and re-read `ledger.json`.

Later asks such as "add Trail Weather from north_labs, paid 4", "mark it unused", "two more buyers" or "what is left?": edit `ledger.json`, run again, reply in the same shape.

## Limits to state when relevant

- The wallet line is an estimate from what was typed in. The marketplace balance is the real number.
- Other sellers is a count of distinct labels with the user's own label left out. It is not a rule verdict, and whether an unused purchase counts is for the organisers.
- Earned assumes every buyer paid the listed price. Points are not calculated: this skill does not know the scoring wording.

## No Python available

Write the same sections by hand, label every total "added by Claude, not by the script", count seller labels rather than listings, and leave the user's own label out.
