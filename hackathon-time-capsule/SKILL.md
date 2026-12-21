---
name: hackathon-time-capsule
description: Seal a time capsule for a hackathon team - a short letter to their future selves plus three answers (what they hope still works, what they would tell themselves, one prediction), written to CAPSULE.md with an open-on date six months out, commit facts counted by a script and a SHA-256 seal. Use when the user asks for a time capsule, a letter to our future selves or a keepsake to open later, or wants to open or verify an existing CAPSULE.md.
---

# Hackathon Time Capsule

Author: AVemmos. A keepsake that looks forward. `capsule.py` (in this folder, Python 3.7+, standard library, no network) does the dates, the counting, the folding and the seal. You do the reading, the three questions and a short letter. Run the script from the user's project folder, using its full path.

## Seal a capsule

1. Run `python3 capsule.py --selftest` once (try `python` if `python3` is missing). Expect `SELFTEST: 16/16`. If it fails, say so and stop.
2. Read, read-only: the README, and `git log --format=%s -n 40` (subjects only). Do not ask git for author names or emails. Run no git command that writes.
3. Ask the three questions in one message, each tied to one real thing from the README where you can:
   - What do you hope still works in six months?
   - What would you tell yourselves?
   - What is your one prediction?
   Ask once. Keep the answers word for word. A blank answer stays blank; never fill one in.
4. Draft the letter: 120 words or fewer, "we" voice, to the team's future selves. Say what the project was on sealing day, using only the README, the subjects and what the team typed.
   - No commit counts or times: the script adds those itself.
   - No predictions, metrics, users, prizes or rankings of your own. No comparing with other teams.
   - No person's name unless the team typed it. Jokes only about objects (the wifi, the coffee, the laptop fan), never about people, code quality or commit messages.
   - A missing fact is left out, not guessed.
5. Show the draft and ask "Seal it?". Wait for a yes.
6. Write `capsule_answers.json` (UTF-8) with keys `hope`, `tell`, `prediction`, `letter`, then run:
   `python3 capsule.py seal --team "<team>" --project "<project>" --answers capsule_answers.json`
   Then delete `capsule_answers.json` (it holds the letter in plain text) and say you did. If CAPSULE.md already exists the script refuses; ask before adding `--force`.
7. Reply with the script's `CAPSULE:` and `SEAL sha256:` lines pasted unchanged, never your own count or date. Tell them to keep the SEAL line somewhere else (team chat, a commit message) and to put the open-on date in a calendar. Do not quote the letter again. Commit only if asked; never push.

No git: ask for the output of `git log --format=%aI` saved to a file and add `--log <file>`, or seal without commit facts. Nothing is estimated. `--months N` changes the wait.

## Open or verify

- "Open our capsule": run `python3 capsule.py open` and paste its lines unchanged. If it says too early, pass that on kindly; add `--early` only when the user says to open it anyway.
- After the letter, ask about each of the three answers: held, melted, or too early to tell? No score. Offer to save the notes in `CAPSULE_OPENED.md`. Never edit CAPSULE.md: any change breaks the seal.
- "Was it edited?": run `python3 capsule.py verify --kept <the seal they kept>` and paste the SEAL line.

## Say these limits plainly

- ROT13 is wax, not a lock. Anyone can open early; the script only says how early. The draft also stays in this chat.
- The seal line inside the file catches accidental edits. A deliberate edit can rewrite it too, so only a seal kept elsewhere shows that.
- Commits are those reachable from the current branch, template or fork commits included, with times as each commit recorded them.
- Nothing reminds anyone in six months, and the only clock is the computer's.
