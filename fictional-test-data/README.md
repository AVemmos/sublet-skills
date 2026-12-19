# Fictional Test Data

Claude skill by AVemmos. Seeded, clearly fictional people, support tickets, invoices and member lists, for demoing privacy and data agents without real personal data.

## Install
Copy the `fictional-test-data` folder into `~/.claude/skills/`. Needs Python 3 (standard library only). Then run `python3 fakedata.py --selftest` and expect `12/12`.

## Example prompts
- Make 5 fictional support tickets as plain text, seed 7, with an answer key, so I can demo a redactor.
- Give me a member list CSV with planted data-quality problems and tell me what the agent should find.
- Shape three fictional people to this test prompt: <paste the listing's test prompt>
- Here is my redactor's reply. What did it leave behind?

## Without Claude (kind first, then options)
```
python3 fakedata.py tickets --n 5 --seed 7 --format text --key fakedata_key.json
python3 fakedata.py members --n 8 --seed 7 --format csv --dirty
python3 fakedata.py check fakedata_key.json redacted.txt
```

## What makes the values safe
Emails on example.com, phones in 555-0100 to 555-0199, SSNs in area 000, invented streets and towns with ZIP prefix 000, three widely published processor test card numbers, invented surnames.

## Honest notes
- A full name can still coincide with a real person; the contact details and IDs are what is reserved.
- `check` is an exact text match: it catches a value left whole, not a partly masked one.
- US-style formats, English only. `--key` overwrites the file you name.
- It calls no agent and uses no network. Traced by hand by the author, not run against any marketplace agent.
