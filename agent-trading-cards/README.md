# Agent Trading Cards

A small, kind Claude skill by AVemmos. It turns the agents and skills you bought on the marketplace into `cards.html`: one printable trading card per listing, nine per page, 63 x 88 mm each.

## On each card
- Listing name and seller label, as the listing shows them
- Price paid, or "not recorded"
- Special move: the listing's own test prompt, word for word (or "a mystery" if it prints none)
- Optional role in your project, in your words
- A striped border, initials and a winter type, all seeded by name + seller, so the same listing always gets the same card
- A "home-made" ribbon on your own listings

No ratings, rarity or power levels. Every card is equal.

## Install
Copy the `agent-trading-cards` folder into `~/.claude/skills/`. Needs Python 3 (standard library only). No network, hosting, accounts or API keys.

## Example prompts
- Make trading cards for the agents I bought. (then paste the listings and say what you paid)
- Make trading cards for Snow Day Planner. I am my_label. I bought Trail Weather (north_labs) for 4 credits, test prompt: Weather in Truckee? And Day Plan Maker (pinecone) for 6; its listing prints no test prompt.
- Add a card for my own listing Group Vote.
- Only the cards from north_labs, please.

## Without Claude
```
python3 cards.py --selftest        # expect 12/12
cp cards.example.json cards.json   # then edit
python3 cards.py cards.json --source listings.txt
```
`--source` is optional: a text file with the listings you pasted. Cards whose name, seller and move are all found in it say "matches pasted listing"; the rest say "as typed".

## Printing
Open `cards.html`, print at 100% scale with background graphics on, and cut along the card edges. Check print preview first.

## Honest notes
- A card with no seller label is refused, never guessed. So are duplicates and prices that are not numbers.
- The script prints only what is in `cards.json`. It cannot see your purchases or balance.
- "Other sellers" is a count of labels, not a rule verdict.
- The source check is a substring match, so a very short label can match by accident.
- Long names and moves are cut with a visible `[...]`.
- Traced by hand by the author; not tested on every browser or printer.
