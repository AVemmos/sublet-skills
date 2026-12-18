---
name: one-file-demo-page
description: Builds demo.html, a single self-contained page (no dependencies, no build step, opens from a local file) that shows a multi-agent hackathon project on a projector, with a left-to-right flow, one card per component (listing name, seller, role, pasted sample input and output) and a credits footer. Use when the user asks for a demo page, projector page, something to show on screen, a visual or flow page for a project made of chat agents or skills, or a fallback slide for a final project with no front end (SUBLET, Agentverse, hackathon submissions).
---

# One-File Demo Page

Author: AVemmos

Write `demo.html`: one self-contained page a team can put on a projector for a project built from chat agents and skills. Always fill `template.html` from this skill's folder. Do not design a new page or add libraries.

## 1. Inputs

- Project name and one-line tagline.
- The team's own seller label.
- Steps in call order. Per step: full listing name, seller label, kind (agent, skill or our code), one-sentence role in this project.
- Per step, optional: sample input, sample output, and where the sample came from.
- Optional: how many other sellers the team believes the rules require; `dark` theme.

A pasted Final Project Composer plan or component list is a valid source for the steps. If SUBLET MCP tools are connected you may look up a listing to confirm its seller; otherwise use only what the user gave.

Ask (one short message) only when a bought component has no seller, or a name could match several listings (the shelf has several 'Scout' and 'RiskGuard' listings): ask for the full listing name and seller. For anything else, build with what you have and report the gaps.

## 2. Content rules

1. Never write a sample input or output yourself. Only text the user pasted goes in a `<pre>`, verbatim. If missing, write `No sample pasted yet.`
2. Every card gets exactly one badge: `real run` (user says they ran the component and this is its reply), `from listing` (the listing's own test prompt or example), `source not stated`, or `no sample yet`.
3. A sample over 12 lines or 700 characters is cut at a line end and ends with `[trimmed for the slide]`. Do not reword, summarise or correct it.
4. Replace anything that looks like an API key, token, password, email or phone number with `[removed]` and tell the user which card.
5. Escape `&`, `<` and `>` in all inserted text.
6. No external URLs, scripts, fonts, images or tracking. An image URL in a sample stays as text unless the user asks to embed it; then add an `<img>` under that `<pre>` and warn that it needs network.
7. Unknown seller: write `seller to confirm`, never guess, and leave it out of the count.
8. Roles say what the team told you the component does here. Add no claims of speed, accuracy, 'live' or 'tested'.

## 3. Fill the template

- Flow: one `.node` per step, left to right, with an `.arrow` between nodes and none after the last. `data-step` is the step number. Label: `N. short name` (24 characters at most; the full listing name goes on the card) with the seller label or `our work` in `<small>`. A component called twice: repeat its node with the same `data-step` and keep one card. Parallel steps: keep one row in demo order and write 'runs alongside step N' in the role.
- Cards: one per step, in order, same `data-step`. Our own work gets class `own` on its node and card and reads `by <team label> (our work)`.
- Credits: one `<li>` per bought component with full listing name, seller and a role of about six words. Own-work line: `Built by <team label>: <what they made>`.
- Seller line: count distinct seller labels other than the team's, case-insensitive, per label and not per listing. Write `Components from N other sellers: a, b.` If the user gave a required number R, add `The team reads the rules as needing at least R.` Never write that a rule is met or passed; this skill does not know the official wording.
- `dark`: use `<body class='dark'>`.
- Remove the template comments and every `{{...}}`.
- More than 7 steps: build it, then warn that the flow row will wrap and suggest merging glue steps.

## 4. Deliver

Write `demo.html` in the project folder. If it already exists, change only the cards the user named. With no file access, reply with the whole file in one code block.

Check before finishing: every node's `data-step` has a card, every card has a badge, no `{{` is left, and no `http` appears outside pasted samples.

Then reply briefly with:
- The path and how to open it (double-click, or `open`, `xdg-open` or `start`), and F11 for full screen.
- Keys: Right/Left spotlight a step, Esc overview, D dark, click a step.
- Open items: missing samples, sellers to confirm, anything removed.
- One reminder: the page is static and does not call the agents. If a live call stalls on stage, spotlight that card, show its `real run` sample and say it is from an earlier run.

Do not add other files, frameworks or build steps.
