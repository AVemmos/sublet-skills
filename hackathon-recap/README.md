# Hackathon Recap

A Claude skill that writes an honest post-event write-up from your README and git log, and thanks the sellers you built on. Author: AVemmos.

## What you get

`RECAP.md` in your project folder:

- **Post**: up to 120 words, LinkedIn style
- **Blog**: up to 400 words
- **Thank-yous**: one line per seller label
- **What we would do next**: three bullets
- `[TODO: ...]` wherever a fact is missing. Claude is told to invent no users, metrics, rankings or prizes.

`recap_check.py` (Python 3.7+, standard library, no network) counts words per section, flags numbers found nowhere in your sources, lists claim words your sources never use, and flags a seller with no thank-you.

## Install

Copy the `hackathon-recap` folder into `~/.claude/skills/`, then run once:

```
python3 recap_check.py --selftest
```

It should print `12/12 passed`.

## Example prompts (in your project folder)

- Write our hackathon recap. My seller label is my_label. We used Current Weather Data (dbakhru) for conditions and Roamie (sharanya36) for the day plan, both in the final build. I built the voting step. Team of 2.
- Recap, post only, limit 80 words.
- Thank-yous only: we used Roamie (sharanya36) and Shelf Elf (jyeh2).

No repo at hand? Paste the README and the output of `git log -50 --date=short --pretty=format:"%ad %s"`.

## Run the check yourself

```
python3 recap_check.py RECAP.md --sources README.md --git --sellers dbakhru,sharanya36
```

Exit code 0 means nothing to fix, 1 means something to fix, 2 means it could not run.

## Honest limits

- The number check is exact matching against your sources. It catches a number that comes from nowhere, not a true number used in the wrong sentence. A commit date also vouches for its year and day of month.
- Claim words are a fixed list, shown for you to review.
- Claude writes the prose, so wording varies. Read it before you post. Nothing is committed or posted for you.
- It reads commit dates and subjects, not code, so vague subjects give a vague recap.
- The author traced the script by hand and has not yet run the skill on a live team repo.
