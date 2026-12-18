# README Bedtime Story

A fun Claude skill by AVemmos. Ask Claude to tell your README a bedtime story and it reads your project's README and retells it as a sleepy winter tale. Your real components become woodland animals, your known issue becomes a snowstorm that passes, and everyone ends up asleep with the tests glowing green.

It is a novelty. It solves no problem except the end of a long hackathon day.

## Install

Copy the `readme-bedtime-story` folder into `~/.claude/skills/` (or `.claude/skills/` inside one project). It is a single SKILL.md: no scripts, no network, no accounts, no API keys.

## Try it

Each of these works as a first message, in a folder that has a README:

- `Tell my README a bedtime story` (about 200 words)
- `Bedtime story for judges` (about 60 words, one paragraph)
- `Tell my README a bedtime story and save as BEDTIME.md`
- `Tell this a bedtime story: <paste any project description>` (no repo needed)

Follow-ups after a story: `again`, `show the cast`, `save as BEDTIME.md`, `add it to my README`.

## What it will not do

- Mock your code, your teammates, other sellers or anyone's tech choices.
- Turn people named in the README into characters, unless you ask.
- Copy keys, tokens, emails or links into the story.
- Invent features, bugs, users or numbers that the README does not mention.
- Run your code or tests, or touch any file other than BEDTIME.md (and your README only if you explicitly say 'add it to my README').

## Honest notes

- It reads README text only. 'The tests glowed green' is a storybook ending, not a test report. If your README mentions no tests or CI, lanterns glow instead.
- Claude writes the story, so wording varies between runs. Word counts (180 to 220, or 50 to 70 for judges) are targets counted by the model and can be off by a few words.
- The sample story in SKILL.md is a hand-written illustration of the format, not captured output. Yours will differ.
- It needs a Claude client that loads skills and can read your files, such as Claude Code. Without file access, paste the README text into the chat.
- The saved file carries a short footer saying it is fiction. Ask Claude to drop the credit sentence if you prefer.

## In a final project

Save BEDTIME.md into your repo as an extra, or read the judges version aloud as the closing line of your demo. Components your README credits to other builders appear as 'visitors from the next valley', named as your README names them.

More from AVemmos (seller label tasos on SUBLET): Final Project Composer, Agentverse Call Adapter and the free SUBLET MCP.
