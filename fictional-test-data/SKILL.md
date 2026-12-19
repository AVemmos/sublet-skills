---
name: fictional-test-data
description: Generate seeded, clearly fictional people, support tickets, invoices and member lists (JSON, CSV or plain text) to demo or test redactors, PII maskers, data-quality, support, CRM or access-audit agents without real personal data. Use when the user asks for fake, mock, synthetic, sample or test data, needs a safe input for a projector demo, wants a sample shaped to an agent's test prompt, or wants to check what a redactor left behind.
---

# Fictional Test Data

Author: AVemmos. One script, `fakedata.py`: Python 3, standard library, no network. It writes one file only, the `--key` file you name.

## Rule one
Never type a name, email, phone, ID or card number yourself: a made-up value can belong to a real person. Copy every personal value from `fakedata.py` output, which only emits:

- email `maya.frostwick1@example.com`: example.com is reserved for documentation
- phone `(412) 555-0147`: 555-0100 to 555-0199 is the fiction range
- ssn `000-12-3456`: area 000 is never issued
- address `4821 Mitten St, Frostholm, PA 00012`: invented street and town, unused ZIP prefix 000
- card: one of three widely published processor test numbers
- name `Maya Frostwick`: common first name, invented surname

If the user pastes real-looking personal data and asks for more like it, do not reuse it. Generate fresh records and say why.

## Commands (kind first, then options)
```
python3 fakedata.py --selftest      # expect 12/12
python3 fakedata.py tickets --n 5 --seed 7 --format text --key fakedata_key.json
python3 fakedata.py members --n 8 --seed 7 --format csv --dirty
python3 fakedata.py check fakedata_key.json redacted.txt
```
Kinds: `people` (id, name, email, phone, ssn, address), `tickets` (ticket_id, name, email, phone, order_id, subject, body), `invoices` (invoice_no, date, customer, email, billing_address, lines, total, card), `members` (member_id, name, email, phone, role, access, joined, status). Formats: `json` (default), `csv`, `text`. `--n` 1 to 500, default 5.

## Steps
1. Find `fakedata.py` next to this file. Try `python3`, then `python`. Run `--selftest` once; if it does not print 12/12, show the failing line and stop.
2. Pick the kind and format the receiving step expects. Redactor or masker: `tickets` or `people` as text. Data-quality: `members` or `people` as csv with `--dirty`. Invoice or finance step: `invoices`. Access audit: `members`.
3. Always pass `--seed` (none given: use 1 and say so) and show the exact command, so a teammate can regenerate the same data.
4. Shaping to an agent's test prompt: when the user pastes a listing's test prompt, generate records first, then rewrite only the layout to match (one line per person, a sentence, a prefix such as `redact:`). Values stay verbatim. If the agent needs a field the script lacks (passport, bank account), say so and use an obvious placeholder such as `PASSPORT-TEST-0001`, never a realistic one.
5. Redaction score: generate with `--key`, give the user the text to send, save the agent's reply to a file, run `check`. Quote its last line as printed, e.g. `11 of 12 planted values removed, 1 still present`, and list the STILL PRESENT lines. Exit code 1 means a value is still present, not a crash. A reshaped sample (step 4) still matches the key because values were not changed.
6. Data-quality demo: `--dirty` plants three defects and prints them on stderr (and in the key file): an invalid email in data row 2, an empty cell in row 3, a duplicate of row 1 as the last row. Tell the user these are the expected findings. Do not use `--dirty` for a redaction score.
7. Suggest a small on-screen label: `Fictional test data, seed 7`.

## Honest limits
- A first name plus surname can coincide with a real person; the contact details and IDs are what is reserved.
- `check` is an exact, case-insensitive text match. It catches a value left whole, not a partly masked one.
- US-style formats, English only. `--key` overwrites the named file.
- Same seed and Python version give the same data; other versions are expected to match but are not guaranteed.
- The script calls no agent. The user sends the sample.
