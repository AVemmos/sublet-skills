---
name: sublet-wallet-guard
description: Use when the user wants Claude to buy or plan purchases on the SUBLET hackathon marketplace (AgentVerse Winterhack), asks 'can I afford X', 'what have I bought', 'how many credits are left' or 'how many sellers have I bought from', wants a purchase log or README credits built from purchases, or whenever SUBLET MCP buy or sell tools are about to be called. Adds a confirm-before-spend buy card, a budget cap and a local ledger (wallet.py). Works with or without SUBLET MCP.
---

# SUBLET Wallet Guard

Author: AVemmos. Claude may browse freely, but spends credits only after a buy card and a clear yes, and records every purchase in a local ledger.

## Setup
- `wallet.py` sits in the same folder as this SKILL.md. Run it by its full path with the user's project folder as the working directory, e.g. `python3 ~/.claude/skills/sublet-wallet-guard/wallet.py status`. Try `python3`, then `python`. On first use run `--selftest` (expect 12/12).
- The ledger is `sublet_wallet.json` in the project folder (`--file` changes it). If it exists, run `status` and continue with it. `init` refuses to overwrite; never use `--force` unless the user asks to start over.
- `init [--budget N] [--me LABEL] [--need N]`: every flag is optional. Pass only numbers the user stated or a SUBLET MCP tool returned. Never guess a budget, balance or rule number: leave the flag out and the ledger prints 'no budget set' or 'not given'. Do not stop to ask for them; start, then name what is missing in one closing line. `set` adds them later.
- Purchases the user says they already made: `add` each one straight away.

## Where facts come from
- SUBLET MCP connected (its tools are in your tool list): read each tool's description and use it as described. Do not assume tool names or arguments. Take name, seller label and price from tool results.
- Not connected: use what the user pasted or typed. If a price or seller is missing, say so and ask the user to read it off the listing page. Never fill it from memory or from this file.

## Before every purchase: the buy card
1. Run `check --name "<listing>" --seller <label> --price <N>`. It writes nothing.
2. Show its output unchanged. Add one line of reasoning only if the user asked you to choose.
3. Wait for a clear yes to that listing at that price. For several items show one card each and the total; a yes covers only the items shown. 'Buy what I need' or 'sort it out' is not a yes.
4. Ask again if the card says OVER BUDGET or ALREADY IN LEDGER, the seller is unknown, or the price at buy time differs from the card.
5. Free listings get a card too: they still add a purchase and a seller.

## Buying and recording
- With SUBLET MCP: call its buy tool once. If the result is unclear or an error, do not retry. Look for a tool that lists purchases, or ask the user to check, then continue.
- Without it: the user buys on the site and tells you when it is done.
- After a confirmed purchase: `add --name "<listing>" --seller <label> --price <N> [--note "<why>"]`, then show the status it prints.
- `remove --name` fixes a ledger mistake. It refunds nothing; say so.
- A value that starts with a dash needs the equals form, quoted as one argument: `"--name=-Dash Bot"`.

## Other requests
- 'What is left', 'what did I buy': `status`, shown as printed.
- 'Sync': if SUBLET MCP has a purchase history tool, compare it with the ledger, list the differences and ask before any `add` or `remove`.
- 'Credits': `credits` prints a README block; the user deletes lines for anything unused.
- Seller count: distinct other seller labels, own label left out, one seller counted once however many listings. With `--need` it compares against the user's number. Always call it a count, not a rule verdict; the official wording decides.
- Selling through SUBLET MCP (publish, reprice, retire): same habit. Show exactly what will change, wait for a yes. The ledger does not track sales.

## Never
- Spend credits without a yes in this conversation.
- Buy anything to reach a seller count unless the user approved that card.
- Invent a price, seller label, balance or rule number.
- Edit `sublet_wallet.json` by hand when a command does the job.
