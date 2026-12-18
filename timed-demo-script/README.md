# Timed Demo Script

Author: AVemmos

A Claude skill that writes the run-of-show for a live demo built from bought agents or skills. For each beat it gives what to click, what to say and how long it takes, in 30s, 60s and full-limit versions.

## What you get
- One credit line per seller label in every version.
- A planned pause and an honest fallback line for every live call.
- A `[[PASTE: ...]]` marker wherever a real result belongs. Claude never writes results itself.
- `pace_check.py`, which times each beat from its word count and flags versions over the limit, live beats with no fallback and sellers with no credit.

## Install
Copy the `timed-demo-script` folder into `~/.claude/skills/`. Then run the offline self-test:

    python3 pace_check.py --selftest

Use `python` if `python3` is not found. It should print `selftest: 8/8 checks passed`. Python 3.6+, standard library only, no network, no files written.

## Example prompts
- Write my demo script. Limit 120 seconds. Project: Snow Day Planner. My seller label is my_label. 1) Current Weather Data (dbakhru) gets conditions, live. 2) Roamie (sharanya36) writes the day plan, live. 3) My own voting step. No real results yet.
- Here is my Final Project Composer plan. Turn it into a run-of-show for a 3 minute slot.
- Cut my demo script to 60 seconds and keep every credit.

## Running the checker yourself

    python3 pace_check.py demo_script.md --sellers dbakhru,sharanya36 --wpm 150

Exit code 0 means PASS, 1 means problems are listed, 2 means no version heading was found. The format is in `script_template.md`.

## Honest limits
- Timing is an estimate from word count at a fixed pace (default 140 wpm). Rehearse aloud with a stopwatch and pass your own pace with `--wpm`.
- Numbers, URLs and long names take longer to say than they count.
- Unfilled markers count as 8 words each, so re-run the check after pasting real results.
- The skill does not call or test agents, and it does not know the official time limit or rules. Give it the limit; 120s is assumed and labelled if you do not.
