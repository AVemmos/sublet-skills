---
name: agent-address-book
description: Keep every Fetch.ai / Agentverse agent address (agent1q...) a project calls in one agents.json plus a generated agents.py with a named constant, seller label and test prompt per agent. Use when the user pastes marketplace listings (SUBLET, Agentverse) and wants the addresses collected, asks for an agents file, address book or constants for the agents they bought, adds, renames or removes a bought agent, or wants agent1q... addresses checked for typos, cut-off copies or duplicates. Not for calling agents or choosing what to buy.
---

# Agent Address Book

`agents.json` is the source of truth; `agents.py` is generated from it. `agentbook.py` (this folder, standard library, no network) lifts addresses out of listing text, checks them and writes `agents.py`. Author: AVemmos.

## Hard rules
- Never type, complete or repair an address yourself. It enters `agents.json` only from `scan` output or from text the user pasted.
- A listing that prints no address, or only `agent1q...`, gets `"address": ""`. Say where it usually is (the agent's Agentverse profile or chat link). Do not guess.
- Copy seller label and test prompt exactly from the listing ("Test prompt:", "Try:", "Try it:"). No test prompt there means `""`; never write one.
- Do not call, test or buy agents, and use no network. Touch only `listings.txt`, `agents.json`, `agents.py`, and the user's code when asked.

## Steps
1. Use `python3`, else `python`. First use: `python3 agentbook.py --selftest` (expect `selftest 11/11`).
2. Save the pasted listing text unchanged as `listings.txt` in the project (append when more arrives). If SUBLET MCP tools are connected and the user asks, read the bought listings through them and save name, seller and description the same way.
3. New book: `python3 agentbook.py scan listings.txt -o agents.json`. Each draft entry has the address and `context` (the text just before it). Fill `key`, `name`, `seller` and `test_prompt` from the listing that address belongs to, and set `"me"` to the user's own seller label if they gave one. Add an entry with `"address": ""` for every bought listing that prints none. Book exists already: run `scan` without `-o` and copy in only the new entries.
4. Keys are short UPPER_SNAKE names from the listing's short name (`WEATHER`, `JOB_SCOUT`). Keep existing keys: code imports them. If asked to rename one, search the project for the old key and list the files.
5. `python3 agentbook.py check agents.json --text listings.txt`
6. `python3 agentbook.py gen agents.json -o agents.py`. It refuses while errors remain and will not overwrite a file it did not write.
7. Only when asked: replace hard-coded `agent1q...` strings in the user's code with `from agents import WEATHER`, and show the diff.

Shape of the file: `agents.example.json`.

## Reading the check
| Message | Meaning | Do |
|---|---|---|
| ERROR address is N characters / has characters / does not start | cut-off copy or placeholder | ask for the full address |
| WARN checksum does not verify | right shape, probably one wrong character | ask the user to copy it again. If every address warns, say the checksum assumption may not fit these addresses and re-run with `--no-checksum` |
| WARN not found in the source text | not in `listings.txt` | copy again, or note the user supplied it directly |
| WARN same address as X | two listings, one agent | keep both keys only if both were bought; say both calls reach the same agent and the prompt decides what it does |
| WARN no address yet / no test prompt | the listing printed none | report as TODO |
| Other sellers: N | distinct labels other than `me` | report the number; it is a count, not a rule verdict |

## What agents.py offers
- `WEATHER`: the address string, or `None` until one is recorded.
- `AGENTS[key]`: name, seller, address, test_prompt.
- `address(key)`: the address, or a clear error if missing.
- `smoke()`: `(key, address, test_prompt)` for agents that have both. Loop it through the call function the project already has; none ships here.
- `credits()`: one Markdown line per listing with its seller label.

## Reply
A table of key, listing, seller, address (first 12 characters, three dots, last 6) and whether a test prompt exists. Then TODOs, the import line and the seller count. Say once: the check shows an address is well formed and matches the pasted text, not that the agent is online or answers.
