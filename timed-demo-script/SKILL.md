---
name: timed-demo-script
description: Writes a timed run-of-show for a live hackathon demo built from bought agents or skills. Per beat it gives what to click, what to say, seconds, one credit line per seller and a fallback line for each live call, in 30s, 60s and full-limit versions checked by a word-count timer. Use when the user asks for a demo script, run-of-show, stage script, speaker notes, what to say in a demo, or to cut a demo to a time limit. Accepts a component list or a Final Project Composer plan.
---

# Timed Demo Script

Author: AVemmos. Write a stage script the presenter reads from: per beat, what to do on screen and what to say, timed against a speaking pace. Three versions: 30s, 60s and the full limit L.

## 1. Inputs
Read them from the message, a pasted component list or a Final Project Composer plan:
- project name and who it is for, in one line
- the user's seller label and what they built themselves
- each bought component: listing name, seller label, role, called live on stage or not
- results from real runs (replies, numbers), if any
- time limit L in seconds, and speaking pace if they know it

Ask once for what is missing, then carry on. No limit given: use L = 120 and say at the top that it is an assumption (this skill does not know the official limit). L of 60 or less: write L and 30 only. No seller label for a listing: write `[[PASTE: seller label for <listing>]]`; never guess one.

## 2. Hard rules
1. Never invent a result. Any reply, number, timing, user count or quote the user did not give becomes `[[PASTE: what goes here]]`. A prompt to type on stage may be suggested, marked as suggested.
2. One CREDIT line per distinct seller label in every version: `<Short name> is built by <label>.` Several listings from one seller share one line. Copy labels exactly as given. When time is short (30s), use SHOW-CREDIT lines (on screen, not spoken) plus one spoken sentence pointing at them.
3. Every beat that calls a component live has LIVE, PAUSE (seconds of silence while waiting) and FALLBACK: one honest line plus what to show if no reply arrives. If the user has a saved reply from an earlier real run, the fallback shows it and says it is saved. If not, it says the call has not returned yet and moves on. Never pretend a call succeeded and never say a listing is broken.
4. The user's own work gets its own beat, apart from bought components.
5. Spoken lines are short sentences in plain words. Say the short listing name (the text before the colon); the full name goes in SHOW-CREDIT.
6. No rule verdicts. Seller counts and time limits are the user's reading of the rules.

## 3. Format
Follow `script_template.md` exactly; the checker parses it. Keys start the line, in capitals: DO, SAY, CREDIT, SHOW-CREDIT, LIVE, PAUSE, FALLBACK. Only SAY and CREDIT words plus PAUSE seconds count toward time.

## 4. Build
Write the full version first, then cut for 60 and 30. Cut beats and sentences; never plan to talk faster.

| Version | Beats |
|---|---|
| L | hook (10%), one beat per live component in call order (55% together), own step (15%), credits and close (20%) |
| 60s | hook, the single most visible live call, own step, credits and close |
| 30s | hook, one result on screen, credits and close |

Word budget per beat: (beat seconds - PAUSE) x wpm / 60. Default 140 wpm, about 2.3 words a second. Aim for 90% of each limit: roughly 60 words for 30s, 125 for 60s, 250 for 120s, less any pauses. Beat budgets must add up to the version limit or less.

## 5. Check
`pace_check.py` sits in this skill's folder (usually `~/.claude/skills/timed-demo-script/`). With a shell, pipe the draft in so no file is written:

```
python3 <skill folder>/pace_check.py - --sellers "label1,label2" <<'EOF'
<draft>
EOF
```

If `python3` is not found, use `python`. On a shell without heredocs, write the draft to the system temp folder (not the user's repo) and pass that path. Add `--wpm N` if the user gave a pace. The checker prints words and seconds per beat and flags OVER LIMIT, BEAT BUDGETS, NO FALLBACK and MISSING CREDIT. Fix and re-run until `RESULT: PASS`, at most three rounds; if still over, drop a beat. Without a shell, count words by hand and say the timings were not machine-checked.

## 6. Deliver
In chat, in this order: assumptions (limit, pace, labels), the versions, the checker totals, then every `[[PASTE: ...]]` marker still to fill, each with the click or command that produces it. Markers count as 8 words each, so re-run the check once real results are pasted. Save a file only when asked: `demo_script.md` in the project root, and ask before overwriting. End with one rehearsal tip: read the 60s version aloud against a stopwatch; own pace = words x 60 / seconds, then re-check with `--wpm`.

Optional pairs, none required: One-File Demo Page for the screen, Demo Safety Net for saved replies, Mock Judge for the questions afterwards.
