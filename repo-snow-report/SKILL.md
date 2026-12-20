---
name: repo-snow-report
description: Read a repo's real counts out as a ski-resort morning report (fresh powder = commits in the last 24 hours, base depth = all commits, visibility = TODO lines, lifts running = branches, cornice = largest file). Use when the user asks for a snow report, ski report, slope report or resort report for their repo or git log, or wants a light, kind closing line with real numbers for a README, team chat or demo. Runs the bundled read-only snowreport.py. Not for code review or commit summaries.
---

# Repo Snow Report

Author: AVemmos. A fun closer built on counts, not opinions. The script counts; you only read the report out.

## Steps
1. Find `snowreport.py` in this skill's folder. The first time, run `python3 snowreport.py --selftest` (use `python` if `python3` is missing). Expect `8/8`. If it fails, show the output and stop.
2. Run it on the user's repo: `python3 <skill folder>/snowreport.py <repo path>`. It is read-only: four git queries (rev-parse, rev-list, for-each-ref, ls-files) and a file scan. No network, no writes.
3. Paste the six output lines unchanged in a code block. The text in square brackets is the real count: do not edit, round or move it.
4. Add at most one sign-off line of your own under the block, clearly yours, e.g. `Ski patrol says: ...`. It may reuse numbers from the report and no others.

## What each line counts
| Line | Real count |
|---|---|
| Fresh powder | commits in the last 24 h (1 cm = 1 commit) |
| Base depth | all commits reachable from HEAD |
| Visibility | lines with TODO or FIXME as a whole word, in tracked text files up to 1 MB |
| Lifts running | local branches |
| Cornice watch | largest tracked file |

## Flags
- `--oneline`: one sentence for a team chat
- `--markdown`: wrapped in a code fence for a README
- `--hours 48`: a different powder window
- `--resort "Snow Day Planner"`: header name (default: folder name)
- `--json`: raw counts

## On request
- "Save it" or "add it to my README": write SNOW_REPORT.md or insert the `--markdown` block where asked. Do not commit or push.
- "Restyle it" (weather channel, lift operator, cocoa hut): rewrite only the words before each bracket, keep every bracket exactly, and add "wording restyled, numbers from the script".
- "Apres-ski": one extra cosy line after the report.

## Kind rules
- No author names, emails or commit messages. The script does not request them; do not add them from elsewhere.
- No jokes about code quality, people, teams or sellers. TODO lines are plans. The largest file is the grandest drift, not a problem. Zero commits is groomed corduroy, a rest day.
- Do not advise, rank or compare. If the user wants a review, say this skill only reads the weather.

## When it cannot run
- `[no git data]` means git gave no answer (not a repo, git missing, or git refused). Report that; do not estimate.
- No shell? Give the user the one-line command and ask for the output. Do not count from a pasted log yourself; if they insist, label each figure "counted by Claude, not the script".

## Honest limits to pass on when relevant
- Local branches only. The powder window uses commit dates. A shallow clone understates base depth.
- A doc or string that mentions TODO counts as a TODO line. Vendor folders (node_modules, venv, dist, build and similar) are skipped.
- The largest file's path is printed as it is, so a name inside a path would show. Read the line before sharing.
- Outside git, the script walks the folder instead and skips hidden folders.
