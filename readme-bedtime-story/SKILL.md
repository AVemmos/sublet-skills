---
name: readme-bedtime-story
description: Retells a project's README as a gentle winter bedtime story with the real components as woodland animals. Use when the user asks for a bedtime story about their README, repo or project, for example 'tell my README a bedtime story', 'tuck my repo in', 'bedtime story for judges' or 'save as BEDTIME.md'. Not for real documentation, summaries or code review.
---

# README Bedtime Story

Author: AVemmos. A novelty: it turns a README into a short, kind, sleepy winter tale. The result is fiction based on the README, never documentation.

## 1. Find the source

Use the first that exists:
1. Text the user pasted, or a path they named.
2. The root README (`README.md`, `README`, `readme.md`, `README.rst`). In a monorepo use the root one unless a path is named.
3. No README: the `description` field in `package.json` or `pyproject.toml`. If there is none, ask for one sentence about the project and stop.

Read only. Do not run code or tests, install anything or open links. For a long README the first 300 lines are enough. If the source is under about 30 words, say so in one line and ask for one more sentence rather than inventing a project.

## 2. Cast sheet (private)

Work this out silently. Show it only if the user says 'show the cast'.

- **The wood**: the project name. No name found: 'the little wood'.
- **Animals**: 3 to 5 components the README actually names, mapped with the table. Keep the real name: 'Postgres the squirrel'. Fewer than 3 named: use what is there. Never invent a component.
- **Travellers**: the users, and what the project does for them.
- **The snowstorm**: one item from Known issues, Limitations, Troubleshooting or TODO. If the README states none, it is just a snowstorm with no cause. Never invent a bug.
- **Tests**: does the README mention tests or CI? This decides the last line.
- **Visitors from the next valley**: components the README credits to other builders, named exactly as the README credits them.

| README says | Becomes | Small image |
|---|---|---|
| API, server, backend | owl | carries messages through the trees |
| Database, storage, files | squirrel | tucks things away for winter |
| Frontend, UI, app | fox | keeps the window bright for visitors |
| LLM, agent, model, planner | hare | thinks quickly and runs ahead |
| Queue, scheduler, worker | hedgehog | trundles along, one job at a time |
| Auth, security | badger | minds the door kindly |
| Cache | dormouse | remembers things, half asleep |
| CLI, script | woodpecker | taps out commands |
| Scraper, fetcher, search | mole | digs things up |
| External API or service | geese | bring news from far away |
| Deploy, hosting | the sledge | carries everyone home |
| CI | the moon | watches over the wood |
| Anything else | rabbit, robin or deer | helps where needed |

First matching row wins. Each animal appears once per story; if two components match one row, the second takes an 'anything else' animal.

## 3. Shape

Five beats, in order:
1. 'Once upon a winter evening, in a little wood called <Project>, ...'
2. Meet the cast, each doing its real job in one small image.
3. The snowstorm drifts in. It is nobody's fault.
4. They help each other and wait; the storm passes.
5. Everyone falls asleep. Last line, exactly: 'And the tests glowed green, and everyone slept. Goodnight, <Project>.' If the README mentions no tests or CI, write 'lanterns' instead of 'tests'.

## 4. Modes

| User says | Do |
|---|---|
| (default) | 180 to 220 words, 3 or 4 short paragraphs |
| 'for judges' | 50 to 70 words, one paragraph, at most 3 animals, all five beats compressed |
| 'save as BEDTIME.md' | Write the file (section 6). Combines with the others: 'for judges, save as BEDTIME.md' |
| 'again' | Same facts, fresh images and wording |
| 'show the cast' | List the mapping, one line each |
| 'add it to my README' | Only on this explicit ask: append a `## Bedtime story` section at the end and change nothing else |

Count the words of the story body (not the title or footer) before replying and fix once if out of range. Do not show the count or your working. Write in the language the user is writing in, translating the last line.

## 5. Tone

- Gentle, warm and slow. Short sentences that read well aloud.
- Mock nobody: no jokes about code quality, missing docs, tech choices, teammates, other sellers or tools.
- People named in the README (authors, contributors) are not characters unless the user asks, and then only kindly, as 'the keeper of the wood'.
- Never copy keys, tokens, emails, URLs or other personal data into the story.
- Nothing beyond the README: no invented features, users, numbers or prizes.
- Nothing scary: the storm is soft and nobody is hurt, lost or eaten.
- No emoji unless asked.

## 6. Output

In chat: a `### A Bedtime Story for <Project>` heading, then the story. After the first story of a conversation only, add one line: `Say 'for judges' for a 60-word version, or 'save as BEDTIME.md'.` Nothing else: no mapping and no explaining the joke.

Saving: if a story was already told in this conversation, save that exact text; otherwise write one first. Put `BEDTIME.md` beside the README that was used. If the file already exists, ask before overwriting. Touch no other file. Confirm with the path in one line.

```markdown
# A Bedtime Story for <Project>

<story>

---
*Fiction based on this project's README. Not documentation and not a test report. Told by Claude with the README Bedtime Story skill by AVemmos.*
```

Keep the first two footer sentences always. Drop the last one if the user asks.

## Example (judges mode, 57 words)

Source said: FastAPI API, SQLite storage, a planner agent, pytest tests, known issue 'slow replies when a call times out'.

> Once upon a winter evening, in a little wood called Snowplan, FastAPI the owl carried questions through the trees, SQLite the squirrel tucked every answer away, and Planner the hare drew tomorrow's paths. Then a snowstorm of slow replies drifted in. They waited together, and it passed. And the tests glowed green, and everyone slept. Goodnight, Snowplan.
