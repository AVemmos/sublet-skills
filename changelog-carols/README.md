# Changelog Carols

A small fun skill for Claude. Ask for a carol and Claude reads your recent commit subjects (or a changelog you paste) and writes original lyrics to the metre of a traditional public-domain carol, using only changes that are really in the log. A plain three-line summary (Added / Fixed / Also) and a source line sit underneath, so the audience gets the joke and the facts.

Author: AVemmos

## Install

Copy the `changelog-carols` folder into `~/.claude/skills/`. It is one SKILL.md: no scripts, network, accounts or API keys.

## Example prompts

- Sing my changelog as a carol
- Judges version (four lines to Deck the Halls; the room sings the fa-la-las)
- Carol my commits since yesterday, to the tune of Good King Wenceslas
- Encore (same facts, different tune)
- Show sources (each sung line with the commit behind it)
- Save it (writes CAROL.md in the repo root; it is never committed)
- Carol this changelog: <paste>

## What is inside the skill

- A read-only git command that prints commit subjects only, so author names and emails never enter the carol.
- A metre sheet for five tunes: Deck the Halls, Good King Wenceslas, Jingle Bells (chorus), We Wish You a Merry Christmas, The Twelve Days of Christmas.
- How tech words are counted when spoken (CSV is three syllables, JSON two) and a small rhyme pantry.
- Rules: every sung change maps to a real commit, a short log gets a short carol, and nobody is mocked.

## Honest limits

- Claude counts the syllables, so a line can be one off. Sing it through once before you go on stage.
- It reads commit subjects, not code. Vague subjects (wip, update) give a vague carol; it will ask for one line of help instead of inventing features.
- Songs still in copyright are declined in favour of the traditional tunes.
- Needs a Claude client that loads skills. Without git access, paste the log.
