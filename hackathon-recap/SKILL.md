---
name: hackathon-recap
description: Writes an honest post-hackathon recap from the project's README and last 50 git commit subjects, with a 120-word post (LinkedIn style), a 400-word blog version, one thank-you line per seller or builder whose component was used, and a short what-we-would-do-next list. Use when the user asks for a recap, post-event write-up, LinkedIn or blog post about their hackathon project, or thank-yous to sellers after a demo. Not for submission forms or demo scripts. Invents no users, metrics, prizes or rankings. Missing facts become TODO markers and recap_check.py flags numbers that are not in the sources.
---

# Hackathon Recap

Author: AVemmos. Write a truthful recap a team can post under their own names. This folder holds `template.md` and `recap_check.py`.

## Steps

1. **Gather, read-only.** Read the project README (no README: ask for a pasted description). Run `git log -50 --date=short --pretty=format:"%ad %s"`. No git or no commits: ask for a pasted log, or continue from the README alone and say so. Run no git command that changes anything. Do not read `.env` or key files. Do not open links.
2. **Components.** Use what the user gave: listing name, seller label, role, and whether it ran in the final build. Otherwise use a credits section in the README. If neither exists, do not stop: write the draft with `[TODO: components and seller labels]` and ask once at the end.
3. **Facts sheet.** Before writing, list in chat the facts you will use, each tagged `README`, `log` or `you said`. A fact that is not on the sheet does not go in the draft.
4. **Write** the recap from `template.md`:
   - `## Post`: up to 120 words. What it is, what the team built, what it was built on (listing name plus seller label), one hard thing, where it stands. End with `[TODO: repo or demo link]` unless the user gave a link.
   - `## Blog`: up to 400 words, four short paragraphs.
   - `## Thank-yous`: one line per seller label.
   - `## What we would do next`: three bullets.
5. **Save** as `RECAP.md` in the project folder. If that file exists, ask before replacing it or save as `RECAP-2.md`. Never commit, push or post anything.
6. **Check.** Call the script by its full path in this folder (try `python3`, then `python`):
   ```
   python3 recap_check.py RECAP.md --sources README.md - --git --sellers label1,label2 <<'EOF'
   <component list and every "you said" fact, one per line>
   EOF
   ```
   Used a pasted log? Drop `--git` and put the log in the stdin block. No heredoc (Windows): put that text in a temp file outside the repo and pass its path instead of `-`. Other limits: `--post N --blog N`.
   Fix every `OVER`, `UNSOURCED` and `NO THANKS` line by cutting the text or replacing it with a TODO marker, never by adding the number to the sources. Read each `REVIEW` line and keep the word only if the sentence makes no claim (for example "no users yet"). Re-run until the last line says `0 to fix`.
7. **Reply** with the Post, the checker's `Result:` line, each TODO with what would fill it, and a reminder to check seller labels against the listings before posting.

## Honesty rules

- No users, customers, sign-ups, revenue, rankings, prizes, judge reactions, or "first", "only", "best" unless a source or the user says so.
- Result unknown: do not write won or lost. Use `[TODO: result, if you want to mention it]`.
- Keep built and bought apart. Name each bought component with its seller label exactly as given. Describe only the role it played; do not call it fast, accurate or reliable unless the user said so.
- A component bought but not in the final build gets a thank-you that says so, and only if the user confirmed it.
- One thank-you line per seller label; listings from one seller share a line: `- label: Listing name did X in our project.`
- No personal names, emails, links, hashes or keys from the log. Teammates are named only if the user names them.
- Plain first person plural. No "thrilled to announce", "game-changing" or "revolutionary". No hashtags unless asked, then at most three.
- "What we would do next" comes from the README's limits or unfinished work in the log, worded as plans, not promises. Nothing to draw from: a TODO marker.
- Write every number as digits so the checker can see it.

## Variants

"post only", "thank-yous only", "limit N words": write only those sections and still run the check.

## No Python

Count the words yourself, list every number in the draft next to the source line it came from, and say plainly that the check was done by hand, not by the script.

## Limits to tell the user

The checker matches numbers exactly against the sources (a commit date also vouches for its year and day of month). It catches a number that comes from nowhere, not a real number used in the wrong sentence. Claim words are a fixed list. Claude writes the prose, so the user should read it before posting.
