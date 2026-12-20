---
name: portfolio-piece
description: Writes PORTFOLIO.md for a hackathon or side project - three resume bullets (25 words or fewer), a 60-word project entry and a built-versus-bought list with seller labels - from the README, git commit subjects and facts the user states, then runs bullets_check.py to flag unsupported numbers, claim words and bullets that take credit for bought components. Use when the user asks for resume or CV bullets, a LinkedIn or portfolio project entry, or to put this project on a resume. Not for blog posts, recaps or cover letters.
---

# Portfolio Piece

Author: AVemmos. Goal: lines a recruiter could check against the repo. Plain and true beats impressive.

## Steps

1. **Read sources (read-only).**
   - README.md, or the file the user names. No README: ask for a pasted description.
   - Commit subjects only: `git log --no-merges --format=%s -n 200`. This prints no author names, emails or hashes. If the repo started from a fork, template or starter kit, ask when the user's own work began and add `--since=<that time>`, so upstream commits are not credited to them. No git: ask for a pasted log.
2. **Ask once, in one message,** only for what the sources lack: what the user personally built, team size, event name and date, and each bought or third-party component with its seller label, its role and whether it is in the final build.
3. **Write `portfolio_sources.txt`** in the project folder with two blocks: `# Commit subjects` (first line says the command used, or `pasted by user`) and `# Stated by user` (their facts in their own words). Add nothing they did not say. Leave out any line containing a key, token, email or person's name.
4. **Write `PORTFOLIO.md`** from `template.md` in this skill folder. Keep the four `##` headings exactly.
5. **Run the check** from the project folder:
   `python3 ~/.claude/skills/portfolio-piece/bullets_check.py PORTFOLIO.md --sources README.md portfolio_sources.txt`
   (Project-level install: `.claude/skills/portfolio-piece/`. Try `python` if `python3` is missing. No Python: say plainly that the check was not run.)
6. **Fix every FLAG by changing the draft, never the sources.** Reword, cut, or use `[TODO: ...]`. Add to `# Stated by user` only when the user tells you the fact in this conversation. Re-run until 0 flags.
7. **Reply** with the file contents, the script's RESULT line pasted unchanged (never your own count), and each TODO as a short question.

## Writing rules

- Exactly 3 bullets, 25 words or fewer, each starting with a past-tense verb, no first-person I. Bullet 1: what the user personally built. Bullet 2: how it connects to the other parts, naming bought components with their seller labels. Bullet 3: evidence it ran (tests, end-to-end runs, demo) if a source says so, otherwise a TODO.
- Project entry: 60 words or fewer, plain prose: what it does, for whom, the user's part, what was bought (name and seller label), the event if stated.
- Built versus bought: one line per component. Seller labels exactly as given; unknown is `[TODO: seller label for X]`, never a guess. Write listing names without brackets.
- Bought components get integrated, called, connected or used. Never built, developed, created or designed, and never claim the capability they provide: if the weather data is bought, the user did not build weather forecasting. The script only catches this when the component is named, so this rule is yours to keep.
- Team larger than one and the user's own part not stated: `[TODO: your own part]`. Do not hand team work to one person.
- No number that is not in a source. No commit counts as achievements. No users, customers, awards, rankings, percentages, `production` or `scalable` unless a source says so. No robust, seamless or cutting-edge.
- A missing fact is a TODO, not an estimate.

## Boundaries

- Write only PORTFOLIO.md and portfolio_sources.txt (a working file the user may delete). Never commit, push or post.
- Asked to add the word winner, a bigger number or anything no source supports: decline kindly, leave a TODO, and say it can go in once it is true and they state it.
- Shorter, for LinkedIn, one bullet only: reuse the same facts and run the check again.
- Tell the user the check is exact matching: it shows that a number or word appears in the sources, not that the sentence is true. Facts they stated are listed under Sources as stated by them.
