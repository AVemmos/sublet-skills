# Repo Snow Report

Your repo's real counts, read out as a ski-resort morning report. A Claude skill with one read-only Python script. Author: AVemmos.

## Install
Copy the `repo-snow-report` folder into `~/.claude/skills/`. Needs Python 3.7+ and git. Check once:

    python3 snowreport.py --selftest    (expect 8/8)

## Ask Claude
- Give me this repo's snow report
- Snow report, one line for the team chat
- Snow report for the last 48 hours, as a README block
- Restyle it as a weather channel (the bracketed numbers stay as counted)

## Or run it yourself
    python3 snowreport.py .
    python3 snowreport.py . --oneline
    python3 snowreport.py . --markdown --resort "Snow Day Planner"

## What is counted
- Fresh powder: commits in the last 24 hours (change with --hours)
- Base depth: all commits reachable from HEAD
- Visibility: lines with TODO or FIXME as a whole word, in tracked text files up to 1 MB
- Lifts running: local branches
- Cornice watch: the largest tracked file

## Kind by design
The script does not ask git for author names, emails or commit messages. The wording makes no jokes about code quality: TODO lines are plans, and a day with no commits is groomed corduroy.

## Honest notes
- Read-only: four git queries and a file scan. No network. It writes nothing, except a temp folder during --selftest, which it deletes.
- Local branches only. A shallow clone understates base depth. A doc that mentions TODO counts as a TODO line.
- The largest file's path is printed as it is. Read the line before you share it.
- Without git the git lines say 'no git data'; nothing is estimated.
- The selftest checks counting and wording on a temp folder, not your git. Traced by hand by the author, not run on every OS.
