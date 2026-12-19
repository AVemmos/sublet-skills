# SUBLET Wallet Guard

A Claude skill by AVemmos, in the SUBLET MCP family. SUBLET MCP lets Claude browse, buy and sell on the marketplace. Wallet Guard makes the buying part safe: a buy card before every purchase, a clear yes from you, and a local ledger of what you spent and with whom.

## Install

Copy the `sublet-wallet-guard` folder into `~/.claude/skills/`. It needs Python 3 (standard library only, no network). Check it once:

    python3 ~/.claude/skills/sublet-wallet-guard/wallet.py --selftest

It should print `selftest: 12/12 passed`.

## Example prompts

- Start my SUBLET wallet: budget 40, my seller label is my_label, rule number 3. I already bought Snow Report (seller_a) for 3 and Trail Planner (seller_b) for 0. Can I afford Gear Picker (seller_c) at 10? (Made-up listings. Expect: fits, 27 left of 40, other sellers go 2 -> 3.)
- Buy <listing name> for me. (With SUBLET MCP connected: Claude shows the card and waits for your yes.)
- What have I bought and what is left?
- Give me README credits from my wallet.

## Without Claude

    python3 wallet.py init --budget 40 --me my_label --need 3
    python3 wallet.py check --name "Gear Picker" --seller seller_c --price 10
    python3 wallet.py add --name "Gear Picker" --seller seller_c --price 10
    python3 wallet.py status
    python3 wallet.py credits

The ledger is `sublet_wallet.json` in the folder you run it from. `init` will not overwrite an existing file.

## Limits

- The ledger knows only what is recorded in it. It does not read your real balance and refunds nothing.
- The seller count is a count of labels, not a rule verdict. Budget and rule number are your inputs; none is assumed.
- The confirm step is an instruction Claude follows, not a technical lock.
- The author has not run the SUBLET MCP path end to end with this skill. Typing the listing details always works.
