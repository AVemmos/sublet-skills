---
name: open-threads
description: Use when the user wants a next-steps, handover or issue list built from what a repo itself marks as unfinished, e.g. "what is left to do", "turn our TODOs into issues", "write ISSUES.md", "draft GitHub issues from our TODO and FIXME comments and README limits". Runs threads.py (offline, read-only) to collect every TODO and FIXME line and every bullet under README headings such as Limits or Known issues, with file and line, then groups them into issue drafts that quote the source. Not for inventing a roadmap or new feature ideas.
---

# Open Threads

Author: AVemmos. Output: ISSUES.md in which every item traces to a file and line. The script counts; you never do.

## Steps

1. `threads.py` sits beside this file. Use `python3`, else `python`. Run `threads.py --selftest` once; expect `SELFTEST: 12/12 passed`. If it fails, report that and stop.
2. In the project root run `threads.py . --json`. Add `--all` if the user wants untracked files too. `source walk` in the count line means git was not used. Zero threads: show the count line, say the repo marks nothing as unfinished, write no file, add no ideas.
3. Group the threads into issue drafts (rules below) and write ISSUES.md from the template. If an ISSUES.md exists without an `OPEN THREADS:` line, the user wrote it: ask before replacing.
4. Run `threads.py . --check ISSUES.md` (same `--all` choice). Fix every NOT CITED, UNKNOWN REF and MISQUOTED by editing ISSUES.md only, never a source file. Repeat until all three are 0, then paste the two script lines (`OPEN THREADS:` and `ISSUES CHECK:`) unchanged at the end of ISSUES.md and of your reply.
5. Only if asked for GitHub issues: run `threads.py --gh ISSUES.md` and show the printed commands. The script never runs them. Run one yourself only after the user has seen it and says so. The quoting is for bash/zsh.

## Grouping rules

- Every thread goes into one issue. Merge only threads that are plainly the same work (same function, or a README bullet and a code TODO saying the same thing). Unsure: keep them apart.
- Title: imperative, 10 words or fewer, from the words of the source line.
- One source per line: backticked `file:line`, then the text in double quotes exactly as the script printed it, `[masked]` and typos included. Use backticked `file:line` nowhere else.
- Next step: one sentence, and only if the source line states it or you opened the file around that line and the code settles it. Otherwise write `[TODO: intent unclear - <question to ask>]`. A bare `TODO` or `FIXME later` always gets the marker. Write `[TODO:` only for these markers.
- No priority, estimate, label, assignee or severity unless the user supplies it. A FIXME is not called a bug unless the line says so. No issue without a source.
- No remarks about code quality or people. A name inside a quoted line stays quoted; assign nobody.

## Template

```
# Open threads: <project>

## 1. <title>
- `src/app.py:12` TODO: "<line as printed>"
- `README.md:40` README [Known issues]: "<bullet as printed>"
Next step: <one sentence, or the unclear marker>

---
<OPEN THREADS line>
<ISSUES CHECK line>
```

Use `---` only once, before the two script lines.

## Limits to tell the user

- Upper-case whole-word TODO and FIXME only (not todo, XXX, HACK). A doc or test string that says TODO counts too.
- README bullets: markdown `#` headings in README* files whose title contains limit, known issue, caveat, roadmap, next steps, future, to-do, not yet or unfinished; first line of each bullet; ticked boxes skipped.
- Git-tracked files up to 1 MB (one read-only `git ls-files`); binary files skipped. `--all` or no git: folder walk, hidden files and vendor folders skipped.
- Runs of 32+ letters, digits, `_` or `-` print as `[masked]`. Shorter secrets in a TODO line are not hidden: read ISSUES.md before publishing.
- The check shows each quote sits at that file and line at scan time. It does not judge the grouping or the next-step sentences. Line numbers move when code changes: re-run.
