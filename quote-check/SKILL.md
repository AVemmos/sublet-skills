---
name: quote-check
description: Runs an offline script that checks every quotation in a draft (README, recap, submission write-up, blog post or saved agent reply) against source files the user names, and reports each one as FOUND, NEAR or MISSING with file and line. Use when the user asks to check, verify or prove that quotes or quotations are word for word from a transcript, interview notes, a paper or an agent reply. Not for numbers, dates or links, and not for judging whether a claim is true.
---

# Quote Check

Author: AVemmos. The script counts; you never do.

## Steps

1. Self-test once: `python3 quote_check.py --selftest` in this folder (`python` if `python3` is missing). Expect `SELFTEST 18/18`. If it fails, say so and stop. Do not check quotes by eye instead.
2. Get the files. The draft holds the quotations; sources are the files they should come from. Pasted text: save each piece to its own file exactly as given (`qc_draft.md`, `qc_source_1.txt`), with no typo fixes or reflowing, and tell the user the file names. Save an agent reply as the plain text it showed, not as JSON or HTML. No source named: ask. Fetch nothing from the web unless asked. Never pass the draft as a source.
3. Run, flags after the files: `python3 <this folder>/quote_check.py DRAFT SOURCE [SOURCE ...] [flags]`
4. Paste the script's rows and its `QUOTES:` line unchanged. Never write your own count, never call a NEAR found, and always pass on an `elided:` note.
5. Before proposing fixes, read each MISSING row. If it looks like an example prompt, a UI label, a title or a scare quote rather than someone's words, ask the user whether it is meant as a quotation. Only after a no, re-run with `--exclude "its first words"` (repeatable). Excluded spans are printed and counted as `excluded N`. Never drop one silently, and never exclude a NEAR.
6. For each remaining NEAR or MISSING: open the source at the line shown, show the source wording and offer three options: correct the quote, turn it into a paraphrase without quote marks, or name another source file. Edit the draft only when asked, then re-run and paste the new line.
7. Never change a source file so that a quote passes. Decline in one sentence.

## Reading the output

- FOUND `file:line`: the exact words are in one source, as whole words. A quote that starts or ends inside a word or number ("5 hours" against "15 hours", "able" against "unable") is NEAR, not FOUND. Ignored: line wrapping, spacing, curly or straight quote marks, and punctuation or `*` `_` at the two ends. An em dash, `--` and a spaced hyphen are read alike; an unspaced hyphen is not.
- A quote with `...` is FOUND when its pieces appear in that order in one file. One source line is listed per piece (`notes.txt:4,18`). An `elided:` note means more than 40 source words lie between pieces: show the user both passages.
- NEAR: close, not exact. The rows under it show draft words against source words. Not counted as found.
- MISSING: no match. `closest file:line` is a hint, not a match.
- SKIPPED: quoted spans under 3 words; listed, not checked. EXCLUDED: spans passed with `--exclude`.
- Exit code: 0 only when every checked quote is FOUND; 1 when any is NEAR or MISSING; 2 for unreadable files or nothing checked.

## Flags

`--exclude TEXT`, `--ignore-case` (the line then ends `case ignored`), `--no-blockquotes` (when `>` lines are notes), `--min-words N` (default 3), `--near 0.85`, `--json`.

## Limits to state when relevant

- It shows the words are in the file. It does not show who said them, that the source is genuine, or that the quote is fair in context. An elided quote can join pieces from different speakers.
- Checked: "double" and curly double quotes, and `>` blockquotes (a `>` line starting with a long dash or `--` is read as attribution). Not checked: 'single' quotes. Only fenced code blocks are left out; indented ones are read. An odd number of straight quote marks in a paragraph mispairs the rest of it.
- [Bracketed] edits, bold inside a quote and translated quotes show as NEAR or MISSING.
- A short common phrase can match by chance; raise `--min-words` for strict runs.
- Sources are read as plain text. JSON escapes (`\n`, `\"`) and HTML tags inside a sentence break exact matching: convert PDF, JSON and HTML to plain text first.
