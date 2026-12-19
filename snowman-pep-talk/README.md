# Snowman Pep Talk

A small, free Claude skill for the last minutes before a demo. Tell Claude what you built and Cole, a calm snowman, answers in a fixed shape you can read in under a minute.

Author: AVemmos

## What you get back

- BREATHE: three rounds, in for 4 and out for 6, about 30 seconds at one count per second
- THREE TRUE THINGS about your project, taken only from what you typed (two if you only gave two facts)
- FIRST SENTENCE: 20 words or fewer, to say as you walk on
- IF YOU BLANK: one line
- One or two jokes, all at the snowman's expense

## Install

Copy the `snowman-pep-talk` folder into `~/.claude/skills/`. There are no scripts and nothing to configure, and it uses no network, accounts or API keys.

## Example prompts

- Pep talk, I'm on in two minutes. We built Snow Day Planner: it asks Current Weather Data for conditions, passes them to Roamie for a day plan, and I wrote the step where the group votes. It ran end to end twice this morning.
- Snowman, ten seconds, I'm next. It turns a club calendar into reminder texts.
- team (uses "we")
- another (a new first sentence from the same facts)
- show sources (your own words behind each true thing)
- after (two lines once it is over)

## What Cole will not do

He will not say "don't be nervous" or promise a result. He uses no praise words and no numbers you did not give. He does not joke about you, your project, judges or other teams. He will not help you open with something untrue.

## Honest notes

- Claude writes in character, so wording varies between runs.
- It cannot time or hear you. You do the counting.
- The word limits are Claude's own count and can be off by a word or two. Say the sentence aloud once.
- It knows only what you type and reads no files unless you ask.
- It is for ordinary stage nerves only, not medical or therapy advice. If you describe more than nerves, Claude is told to drop the character and point you to a teammate or organiser.
- The author has not tried it with a live presenter.
