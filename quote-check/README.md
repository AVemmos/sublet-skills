# Quote Check

A Claude skill with an offline script that checks whether every quotation in a write-up appears word for word in the source files you name.

## What you get
- quote_check.py: Python 3.7+, standard library only, no network, writes no files
- Every quotation marked FOUND (file and line), NEAR (with the words that differ) or MISSING
- Whole words only: "5 hours" is not found in "15 hours", nor "able to help" in "unable to help"
- A quote joined with ... lists one source line per piece, with a note when the pieces lie far apart
- `--exclude TEXT` for quoted spans that are not quotations (example prompts, labels). They are listed and counted, never dropped silently
- One line for a slide: `QUOTES: 5 of 6 found | near 1 | missing 0 | skipped 0 short | excluded 0 | sources 2`
- SKILL.md so Claude saves pasted text untouched, runs the script and pastes its line, never its own count

## Install
Copy the `quote-check` folder into `~/.claude/skills/`, then run `python3 quote_check.py --selftest` (expect `SELFTEST 18/18`).

## Example prompts
- Check the quotes in RECAP.md against notes/interviews.txt
- Are the quotes in my README word for word from replies/scout.txt and replies/roamie.txt?
- Check my quotes. Source: <paste>. Draft: <paste>.

## Without Claude
`python3 quote_check.py DRAFT.md source1.txt source2.txt [--exclude TEXT] [--ignore-case] [--no-blockquotes] [--min-words 3] [--near 0.85] [--json]`

Put flags after the files. Exit code: 0 only when every checked quote is FOUND, 1 when any is NEAR or MISSING, 2 for unreadable files or nothing checked.

## Honest limits
- Text matching only. It shows the words are in the file, not who said them, that the source is genuine, or that the quote is fair in context.
- Checks double and curly double quotes and `>` blockquotes. 'Single' quotes, [bracketed] edits, bold inside a quote and translated quotes are not handled. Only fenced code blocks are left out.
- Quoted spans under 3 words are listed as skipped. A short common phrase can match by chance.
- An em dash, `--` and a spaced hyphen are read alike; an unspaced hyphen is not.
- Sources are read as plain text; convert PDF, JSON and HTML first.
- Traced by hand by the author, not run on every OS or on a live team write-up. Run the selftest first.

Author: AVemmos
