# One-File Demo Page

A Claude skill that writes `demo.html`: one page for the projector showing a multi-agent project's flow, a card per component with the samples you paste, and seller credits. No dependencies, no build step, no network. It opens from a local file.

Author: AVemmos

## Install

Copy the `one-file-demo-page` folder into `~/.claude/skills/`. It contains `SKILL.md` and `template.html`.

## Example prompts

- Make a demo page. Project: Snow Day Planner. My seller label is my_label. Steps: 1) Current Weather Data (dbakhru) gets conditions. 2) Roamie (sharanya36) writes the day plan. 3) my own voting step. Step 1 sample from a real run: input '...', output '...'. No Roamie sample yet.
- Here is my Final Project Composer plan. Turn it into a demo page, dark theme.
- Add this Roamie reply to card 2 in demo.html. It is from a real run.

## On stage

- Right/Left: spotlight the next or previous step and dim the rest.
- Esc: back to the overview. D: dark theme. Clicking a step in the flow also spotlights it.
- F11 for full screen; browser zoom if the room is large.
- If a live call stalls, spotlight that card, show its `real run` sample and say it is from an earlier run.

## Limits

- The page is static. It does not call your agents and shows only what you paste.
- Claude is instructed never to write a sample itself. Each sample carries a badge: real run, from listing, source not stated or no sample yet.
- The seller count is a count by seller label, not a rule verdict. Check the official rule wording yourself.
- Not tested on every browser. Open it in your demo browser before you present.
