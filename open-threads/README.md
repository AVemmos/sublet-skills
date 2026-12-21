# Open Threads

A Claude skill that turns what your repo itself marks as unfinished into ISSUES.md: every TODO and FIXME line, plus every bullet under README headings such as Limits or Known issues, each with its file and line. Claude groups them into issue drafts that quote the source, and writes `[TODO: intent unclear - ...]` where a line does not say what to do. Author: AVemmos.

## Install

Copy the `open-threads` folder into `~/.claude/skills/`. Needs Python 3.7+; git is optional. Run `python3 threads.py --selftest` first (expect 12/12). It has been traced by hand, not run on a live team repo.

## Example prompts

- Turn our TODOs, FIXMEs and README limits into ISSUES.md.
- What did we leave unfinished? Group it for the person taking over.
- Print the gh commands for those issues, but do not run them.

## Without Claude

- `python3 threads.py .` lists the threads and prints the count line
- `python3 threads.py . --all` walks the folder instead of asking git
- `python3 threads.py . --check ISSUES.md` verifies refs and quotes
- `python3 threads.py --gh ISSUES.md` prints gh commands and never runs them

## Limits

Upper-case whole-word TODO and FIXME only. README sections are found by markdown heading words. The check shows a quote sits at that file and line at scan time, not that the grouping is right. Only runs of 32+ key-like characters are masked, so read ISSUES.md before publishing. The full list is in SKILL.md.
