---
name: submission-write-up
description: Writes a hackathon submission write-up from a README or pasted description plus a component list. Produces a one-line tagline, 50, 150 and 400-word project descriptions, a built-versus-bought table by seller label, a limits section, and fills any pasted submission form fields to their word or character limits, marking unknowns TODO. Use when the user asks for a project description for a submission form, a Devpost-style write-up, help submitting a hackathon project (SUBLET, AgentVerse Winterhack or other), or to cut a description to a word limit.
---

# Submission Write-Up

Author: AVemmos. Writes `SUBMISSION.md` and checks it with `check_writeup.py`. The author of this skill has not seen the official submission form or rule wording. Say so once in your reply and treat every length and rule number as the user's input.

## 1. Inputs
- Project text: `README.md` in the working folder if it exists, or what the user pasted. Read only files the user points to.
- Components: name, built or bought, seller label, role, and whether it was run for real.
- The user's own seller label.
- Rule number: how many distinct other sellers the rules need. If not given, do not assume one; count only.
- Form fields, if pasted: question text plus word or character limit.

Ask one round of at most 4 questions for what is missing, then write anyway with TODOs. The user is on a deadline.

## 2. Truth rules
- Use only facts from the README, the paste or the user. No invented users, metrics, benchmarks, awards, team names, emails or URLs.
- Unknown fact: write `TODO: what is needed` in its place. Never fill in a guess.
- Copy seller labels exactly. Never derive a label from a listing name.
- Bought components get verbs like 'calls', 'uses', 'bought from'. Own work gets 'I built' or 'we built'. Never present a bought component's ability as the user's work. Prompts, glue code and UI the user wrote count as built.
- Verified column: `real run` only if the user says they ran it or shows a transcript; otherwise `not run yet`.
- State limits plainly; do not soften them away.

## 3. Write
Copy the structure of `template.md` exactly; the checker reads the heading names and the table columns. Save as `SUBMISSION.md` in the project root and ask before overwriting. If the user wants chat only, write no file and pipe the text to the checker with `-`.

- Tagline: one line, 12 words or fewer, saying what it does and for whom.
- Short (max 50 words): what it is, who it is for, and 'N components bought from M other sellers'.
- Medium (max 150): problem, what one run does in order, what is built versus bought with seller labels, one limit.
- Long (max 400): problem and user; one run step by step; what I built; what I bought, naming every bought listing with its seller label; what has been run end to end; limits; next step.
- Descriptions are plain prose: no headings, bullets, bold or links, because forms are plain text boxes. Aim for 85 to 100 percent of each limit.
- Table: one row per component. Source is `built` or `bought`. Listings from one seller get separate rows but count as one seller. Fill the 'Distinct other sellers' line from the checker's count.
- Limits: 3 to 5 bullets (depends on agents being online, untested paths, simulated or pasted data, stale live data).
- Form fields: one `### Field name (limit: N words)` or `(limit: N chars)` heading per pasted field, answer below it. Re-cut the closest description to fit rather than writing new claims. Fields you cannot know (video link, team, track) get TODO. If none were pasted, keep the template's note.

## 4. Check
Run the script from this skill's folder:

`python3 <skill folder>/check_writeup.py <project>/SUBMISSION.md --me LABEL --sellers N`

Use `python` if `python3` is missing. Leave out `--sellers` when the user gave no number. `-` instead of a path reads stdin. `--selftest` should print 9/9.

Fix every FAIL by cutting words, never by dropping a seller credit or a limit. Re-run until no FAIL remains. Fix WARN lines or explain them. TODO lines stay until the user answers. If you cannot run code, count by hand and say the counts are estimates.

## 5. Reply
Give the checker's RESULT line, the tagline, the table, each TODO as a question, and one reminder to compare lengths, questions and the seller rule with the official form. Do not submit, post or send anything.
