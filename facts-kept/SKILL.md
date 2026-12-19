---
name: facts-kept
description: Runs facts_kept.py (offline, standard library) to check that a rewritten, translated, summarised or restyled text still contains every number, date, time, link, email, code and {placeholder} from its source. Use when the user asks whether a rewrite or an agent's reply kept the facts, wants a proof line for a demo or README, or passes text through a rewriting, translating or summarising step. Not a truth or fact-checking tool.
---

# Facts Kept

Author: AVemmos. The count comes from a script, not from your own reading.

## Steps

1. Find `facts_kept.py` next to this file. Use `python3`, else `python`. Once per session run `--selftest`; the last line must be `12/12`. If it is not, say so and report no results from it.
2. Write the source and the output to two files exactly as received (`fk_source.txt`, `fk_output.txt`). Copy; never retype, trim or tidy. If the output is an agent reply with wrapper parts (a KEPT list, notes, a JSON envelope), save only the rewritten text and tell the user what you left out. A KEPT list would otherwise prove itself.
3. Run `python3 facts_kept.py fk_source.txt fk_output.txt`.
4. Show MISSING and ADDED as printed. For each MISSING item, find what replaced it in the output and say which it looks like: a changed form (`2025-12-18` became `18 de diciembre`) or a real change or loss (`B12` became `B21`, a link is gone). The user decides which changes are fine.
5. Only for changes the user accepts, rerun with `--map "OLD=>NEW"` (NEW exactly as worded in the output) or `--digits`. Never add these flags on your own to raise the count.
6. Names and plain words are not detected. Ask which names or terms must survive and pass each as `--keep "TERM"`.
7. Report the last line (`FACTS KEPT: ...`) unchanged in a code block, with the flags you used under it. Reply in the user's language, but never translate or reword that line.

## Flags

| Flag | Effect |
|---|---|
| `--keep "UA 212"` | term must appear in the output as written; counts as one fact |
| `--map "OLD=>NEW"` | OLD counts as kept if NEW is in the output; NEW is not listed as ADDED |
| `--digits` | numbers compared by digits only: `1,500.50` equals `1.500,50` (and, wrongly, `1.5` equals `15`) |
| `--strict` | exit code 1 on ADDED as well |
| `--json` | machine-readable result |

Exit code: 0 nothing missing, 1 something missing. In Python: `from facts_kept import compare`, then `r = compare(src, out)` and read `r['missing']`, `r['added']`, `r['proof']`.

## Reading the result

- Translation or restyle: every item should be kept. ADDED is usually a reformatted or invented number.
- Summary: MISSING is expected, so call it dropped. ADDED matters most: a number or link that is not in the source. Use `--strict`.
- `0 of 0 (no facts found)` is not a pass. Say there was nothing checkable.
- A short unit glued to a number (`9am`, `20x`) is read as the number. Mixed codes (`B12`, `agent1q...`) must match exactly.
- Month names are words: `December 18` is checked as `18`.

## Never

- Say verified, accurate or all facts correct. The script shows that a value is present in the output, not that it is true or in the right sentence.
- Give a count you worked out yourself. Only the script's line.
- Imply repeats were checked: each distinct value counts once.
