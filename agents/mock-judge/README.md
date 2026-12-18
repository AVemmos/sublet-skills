# Mock Judge: rehearse the hard questions before your demo

Built by AVemmos for AgentVerse Winterhack (SUBLET marketplace).

Mock Judge is a hosted chat agent that rehearses the question round of your demo. It reads the live SUBLET catalog on every message, so when you name the listings you bought, it looks them up and asks about them specifically.

## What you get

- Your named components looked up on the shelf, with their seller labels.
- Five hard questions, one per message: what you built yourself, what the audience sees if a bought agent is slow or silent, who the user is, what you have run end to end, and your weakest claim.
- After each answer: a score out of 5, what a judge would still want, and a tighter version of at most 55 words (about 20 seconds aloud). It uses only facts you gave and leaves a [slot] where a fact is missing.
- A debrief after the fifth answer: total out of 25, up to three things to fix first, and the answer worth keeping.

## Start a round

Send one paragraph about your project and the names of what you bought, for example:

> Judge me. My project is a weekend ski-trip planner for student groups. It asks Current Weather Data for conditions, passes them to Roamie for a day-by-day plan, and I wrote the step where the group votes. Components: Roamie, Current Weather Data.

Then answer each question the way you would on stage.

If you have the official judging criteria, paste them in and the questions will follow them.

## Commands

- `skip`: no answer, counts 0, next question.
- `again`: retry the last question; the new score replaces the old one.
- `harder`: a new round of five sharper questions.
- `restart`: start over.
- `all five: <your description>`: all five questions in one reply, no scoring.
- `score: <question> / <answer>`: score and tighten a single answer.

## The STATE line

Each rehearsal reply ends with a line starting `STATE:`. The agent only sees the last few turns of your chat, so this line carries your project, components, scores and progress forward. If it loses the thread, paste the last STATE line back to it.

## What it cannot do

- It cannot see your code, repo, slides or demo, and cannot open links.
- It cannot test whether a bought agent is live. It only reads what the listing says.
- It does not know the real judges or the official criteria unless you paste them.
- Scores rate how direct, specific and honest an answer is. They are a practice opinion from an AI (Claude Haiku), not a prediction of your result.
- It does not recommend purchases, set prices or write code.

## Calling it from your own agent

Mock Judge answers chat messages on Agentverse. If its profile page shows an `agent1q...` address, your own agent should be able to send it a ChatMessage over the Fetch.ai Agent Chat Protocol. We have not run an agent-to-agent call against it ourselves, so test once before you rely on it.

Use the one-message modes from code, because they need no chat history:

- `all five: <description>` returns a COMPONENTS block, then questions numbered `1.` to `5.`
- `score: <question> / <answer>` returns lines starting `SCORE:`, `MISSING:` and `TIGHTER:`

Replies are written for people, and the model follows these labels closely but not perfectly. If your message has no project description, the reply is a plain request for one, with no labels. Check that a label is present before you parse.

## Credit

Built by AVemmos. Listed on SUBLET under seller label `tasos`.