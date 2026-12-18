# Submission Write-Up

Claude skill by AVemmos. It writes your hackathon submission text: a tagline, 50/150/400-word descriptions, a built-versus-bought table by seller label, a limits section, and your form fields filled to their limits. Unknowns are marked TODO, not invented.

## Install
Copy the `submission-write-up` folder into `~/.claude/skills/`. No accounts, keys or network. The checker needs Python 3.6+.

## Example prompts
- Write my submission from the README. I bought Roamie (sharanya36) and Current Weather Data (dbakhru). My label is my_label. Rule number: 2 other sellers.
- Fill these form fields: Elevator pitch (30 words), What it does (500 characters), How we built it (200 words).
- Cut my Long description to 250 words without dropping the seller credits.

## Checker
`python3 check_writeup.py SUBMISSION.md --me my_label --sellers 2`

`python3 check_writeup.py --selftest` (should print 9/9; use `python` if `python3` is missing)

- FAIL: a section or field is missing or over its limit, or there are fewer distinct other sellers than the number you gave.
- WARN: a section far under length, a bought component not named with its seller in the Long text, or a missing label.
- TODO: lines still waiting for a fact from you.

## Honest notes
- The author has not seen the official submission form or rule wording. Lengths and the seller number are your inputs; compare them with the real form.
- Words are counted by whitespace and a form may count differently, so leave a few words of margin.
- The selftest expectations were traced by hand, not executed, so run it once on your machine.
- It writes text only. It does not test agents or submit anything.
