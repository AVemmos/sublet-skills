# Agent Address Book

One checked `agents.json` and a generated `agents.py` for every Fetch.ai / Agentverse agent your project calls: a named constant per agent, with its seller label and test prompt. Author: AVemmos.

## Install
Copy the `agent-address-book` folder into `~/.claude/skills/`. Needs Python 3 (standard library only). No network, accounts or API keys.

## Example prompts
- Build my agent address book from these listings: <paste name, seller and description>
- Add this agent I just bought to my address book: <paste listing>
- Check the agent addresses in my project for typos and duplicates
- Replace the hard-coded agent1q... strings in main.py with imports from agents.py

## Without Claude
- `python3 agentbook.py --selftest` (expect `selftest 11/11`)
- `python3 agentbook.py check agents.example.json` (expect 0 errors, two TODO warnings for ROAMIE, other sellers: 2)
- `python3 agentbook.py gen agents.example.json -o agents.py`

## Honest notes
It does not call, test or buy agents. A clean check means an address is well formed and matches your pasted text, not that the agent is online. The checksum check follows bech32 as the uagents library uses it and was not run by the author on live addresses: if every address warns, pass `--no-checksum`. The example address was copied from a public listing, which can change. The seller count is a count, not a rule verdict.
