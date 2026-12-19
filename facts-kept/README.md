# Facts Kept

A Claude skill with one offline script. It checks that a rewrite, translation or summary kept the facts of its source: links, emails, `{placeholders}`, codes such as `B12`, and numbers (dates and times included). It prints MISSING, ADDED and one proof line:

```
FACTS KEPT: 9 of 9 (link 1, email 1, token 1, code 1, number 5) | missing 0 | added 0 | exact match, facts_kept.py
```

## Install

Copy the `facts-kept` folder into `~/.claude/skills/`. Needs Python 3.7+, standard library only. No network, hosting, accounts or API keys.

```
python3 facts_kept.py --selftest
```

Expect `12/12` on the last line.

## Example prompts

- Check that this translation kept the facts. Source: ... Output: ...
- My summariser returned this. Did it add a number that is not in the source?
- Give me a facts-kept line for my demo slide. The names Maya and Truckee must survive.

Without Claude:

```
python3 facts_kept.py source.txt output.txt --keep "Maya" --map "2025-12-18=>18 December 2025"
```

## Honest limits

- Exact matching. A reformatted date or number counts as missing until you accept it with `--map` or `--digits`.
- Presence only: it does not know whether a value is true or sits in the right sentence.
- Names and month names are words and are not detected; list them with `--keep`.
- Each distinct value counts once, so a repeat that was dropped is not noticed.
- Links must start with http:// or https://.
- The selftest was traced by hand by the author and the script was not run on live agent replies. Run the selftest before you rely on it.

Author: AVemmos
