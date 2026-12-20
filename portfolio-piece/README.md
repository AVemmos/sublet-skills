# Portfolio Piece

A Claude skill by AVemmos. It writes resume bullets and a short project entry for your hackathon project from your README and commit subjects, and a script checks every number.

## What you get

`PORTFOLIO.md` in your project folder:
- 3 resume bullets, 25 words or fewer each
- A project entry of 60 words or fewer
- Built versus bought: one line per component with its seller label
- Sources: what came from the repo and what you stated yourself
- `[TODO: ...]` wherever a fact is missing

`bullets_check.py` (standard library, no network) flags over-long parts, numbers found nowhere in your sources, claim words your sources never use, and text that names a bought component without its seller label or a word such as integrated.

## Install

Copy the `portfolio-piece` folder into `~/.claude/skills/`. The check needs Python 3.7+. Run it once:

`python3 ~/.claude/skills/portfolio-piece/bullets_check.py --selftest` (expect `selftest: 11/11 passed`)

## Example prompts

- Write my portfolio piece. I built the group voting step in a team of 2. Bought: Current Weather Data (dbakhru) for conditions and Roamie (sharanya36) for the day plan, both in the final build.
- Resume bullets for this project. The repo started from a template; my work began on 18 Dec at 10:00.
- Shorter, for LinkedIn.

## Without Claude

`python3 bullets_check.py PORTFOLIO.md --sources README.md portfolio_sources.txt`

Exit code 0 means no flags, 1 means flags, 2 means a file could not be read.

## Honest limits

- Exact matching. It catches a number from nowhere, not a true number in the wrong sentence. Number words (three) and word forms (user versus users) are not matched.
- The credit check only sees text that names the component. Claiming a bought capability without naming it is covered by Claude's writing rules, not by the script.
- Facts you state are recorded as stated by you; nobody verifies them.
- Claude writes the prose, so read it before you send it. Nothing is committed or posted for you.
- Traced by hand by the author, not yet run on a live team repo.
