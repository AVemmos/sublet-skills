---
name: final-project-swap-composer
description: Use when a hackathon final project made of bought marketplace agents or skills must replace, drop or add a component late, for example a bought agent is down, slow, wrong for the job or out of scope, or when the user asks to swap a component, redo README credits after a change, or re-check how many distinct other sellers the project still has. Returns a swap plan, updated credits and a scripted before/after seller count. Not for composing a project from scratch.
---

# Final Project Swap Composer

Author: AVemmos. Sibling of Final Project Composer: that one composes a project, this one changes a component without breaking the plan, the credits or the seller count.

## Collect (ask once for anything missing, then proceed)

- The user's own seller label.
- Current components: listing name, seller label, role. Own work marked as own.
- The change: what is dropped and why, and what replaces it (name, seller label, description), or "nothing yet".
- The number of distinct other sellers the user believes the rules require. If none is given use 2, label it ASSUMED, and mention that some listings on the shelf state 3 creations from 3 builders.
- Optional: real replies pasted from the old or new component, glue code, an earlier Final Project Composer plan.

If SUBLET MCP is connected and returns listings, read name, seller label and description from it. Otherwise use only what the user pasted. Never guess a seller label, address or behaviour: write TODO.

## Steps

1. Write `components.json` in the shape of `components.example.json`. Status is `keep`, `drop` (was in the build, now removed) or `add` (new). Copy each listing name in full; never shorten it or split it at a colon, hyphen or comma. Seller labels exactly as shown on the listing.
2. Run `python3 swap_check.py components.json` (use `python` if `python3` is missing). Add `--need N` when the user gave a number. Exit code 0 means a report was printed, whatever the count says; 2 means the input could not be used. First use: `python3 swap_check.py --selftest` should print 9/9.
3. If you cannot run code, count by hand with the same rules (labels trimmed, lowercased, leading @ removed; own label excluded) and say "counted by hand, script not run".
4. Reply with the three sections below, in this order, nothing before them.

## Reply format

### 1. Swap plan
- **What changes**: the role the dropped component played and which later steps used its output.
- **Contract diff** table with columns Aspect | Old | New. Rows: input it expects, output it returns, output format, speed and limits, how to connect. Tag every cell (seen) if it comes from a pasted real reply, (listing) if from listing text, (assumed) otherwise.
- **Adapter**: the smallest change to the user's glue: prompt wording, parsing, field mapping. Write code only if the user shared code.
- **Re-test first**, in order: (a) the replacement's own listing test prompt, (b) one real input from this project, (c) the next step run on that reply. For each (assumed) cell, name the test that would make it (seen).
- **If the replacement fails too**: the user's own stub, or a recorded reply labelled as recorded. Never invented output.
- **No replacement yet?** State the missing role in one line (what goes in, what must come back) so the user can search the shelf, and give the degraded flow without that step. Do not recommend a listing the user did not paste and MCP did not return.

### 2. Updated README credits (ready to paste)

```markdown
## Credits
Built by <own label>: <own parts>

| Component | Seller | Role in this project |
|---|---|---|
| <listing name> | <seller label> | <role> |

Bought, not in the final build: <listing name> (<seller label>), replaced by <new name>.
```

Keep the dropped component on the last line: the user bought it, so the seller keeps the mention. Give a reason only in the user's own neutral words; never criticise a seller.

### 3. Seller count
Paste the script output unchanged in a code block. Then one plain sentence: the count before, the count after, and the number it was compared with (given or ASSUMED). If the count fell below that number, give the options: a replacement from a seller not already in the build, or keeping the dropped component in a small real role if it works. Say "meets the number you gave", never "you pass" or "compliant".

## Rules
- Sellers are counted by label, not by listing: three listings from one seller are one seller.
- Invent nothing: no replies, addresses, prices, labels or features.
- Stay inside the request: no buying, no messaging agents, no file edits beyond `components.json` and, if asked, the README.

## Limits to state when relevant
- The skill does not call or test agents; (seen) comes only from replies the user pasted.
- Labels are compared as text, so two spellings of one seller count as two.
- The official rule wording is unknown to the skill. Whether a bought but unused component counts is for the organisers; the script shows both counts.
