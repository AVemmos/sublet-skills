---
name: agent-trading-cards
description: Make printable trading cards (cards.html, nine per page) for the marketplace agents or skills a user bought. Each card shows the listing name, seller label, price paid and the listing's own test prompt as its special move. Use when the user asks for trading cards, collectable cards, a card deck or keepsake of bought agents, or a playful seller-credits page for a hackathon project. Runs an offline Python script that refuses a missing seller label instead of guessing.
---

# Agent Trading Cards

Author: AVemmos. Turns the listings a user bought into `cards.html`: one 63 x 88 mm card per listing, nine per printed page. `cards.py` (Python 3, standard library, no network) draws the cards. You only gather facts.

## What is on a card
- Listing name and `by <seller label>`, exactly as the listing shows them.
- Price paid, in credits.
- Special move: the listing's own test prompt, word for word.
- Optional role: what it does in the user's project, in the user's words.
- Decoration seeded by name + seller: striped border, initials, and one of eight winter types (Frost, Pine, Ember, Cocoa, Tinsel, Aurora, Gingerbread, Snowdrift). The types are equal and mean nothing.

No ratings, rarity, power levels, HP or rankings, and no jokes about a seller, listing or person. If asked, say every card in this set is equal and offer the role line instead.

## Steps
1. Gather the listings from pasted text, the user's own words, an `agents.json` or `ledger.json` already in the project, or SUBLET MCP tools if connected. Say which you used. Save listing text you were given or fetched, untouched, as `listings.txt`.
2. Write `cards.json` (shape: `cards.example.json`).
   - `collector`: the user's own seller label, if given. Cards by that seller get a "home-made" ribbon and are left out of the other-seller count.
   - `seller`: copy it from the listing. Not shown? Ask. Never infer it from a name, link, brand or memory. Still unknown: leave that card out and say so.
   - `price`: what the user says they paid. If you only know the list price, ask once whether that is what they paid; without a yes use `null` (prints "not recorded").
   - `move`: the text after the listing's "Test prompt:" label, verbatim, first one only. If there is no such label, use the text after "Try:" or "Try it:". None of these: `""`, and the card calls the move a mystery. Never write, trim or improve a move; the script cuts at 150 characters with a visible `[...]`.
   - `role`: optional, max 60 characters, only from what the user said.
3. Run `python3 cards.py cards.json --source listings.txt` (use `python` if `python3` is missing; drop `--source` when there is no listing text).
4. Relay the script's lines as printed.
   - `REFUSED: ...` means nothing was written. Ask for the missing fact; do not work around it.
   - `AS TYPED: ...` means a name, seller or move was not found in the listing text. Re-check your copy, fix copying mistakes and re-run. If it is the user's own wording, keep it: that card's footer reads "as typed" instead of "matches pasted listing".
   - `Wrote cards.html | N cards | other sellers: M | sheets of nine: K`: paste it. M is a count of labels, not a rule verdict. Quote no rule number unless the user gave one.
5. Tell the user: open `cards.html`; print at 100% scale with background graphics on, then cut along the card edges. For a credits slide, show the page full screen.

## Follow-ups
- Add, remove, reorder, "only seller X": edit `cards.json` and re-run. Card numbers follow file order.
- "A card for my own listing": set its seller to the collector label.
- "Different border or type": both come from the name and seller, so they change only if those do. Say so.
- The script will not overwrite a `cards.html` it did not make; use `-o other.html` or `--force` if the user agrees.
- First use: `python3 cards.py --selftest` should end with 12/12.

## Limits to mention when relevant
The script prints what is in `cards.json`; it cannot see purchases. The source check is a substring match that ignores case and spacing, so a very short label can match by accident. Card size is fixed; names over 70 characters are cut. Not tested on every browser or printer, so check print preview.
