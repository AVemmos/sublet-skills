---
name: final-project-idea-composer
description: Use when a hackathon participant has ALREADY bought or picked marketplace listings (agents or skills) but has no project idea yet. Typical asks are "what can I build with what I bought", "give me project ideas that use Roamie and Scout", "I bought these for the seller rule, now what". Returns 3 project ideas that give every purchase a real job, name the user's own work, flag decoration, and count distinct other sellers with an offline script. Not for choosing what to buy, and not for planning an idea the user already has.
---

# Final Project Idea Composer

Author: AVemmos. For people who bought first and need the idea second. One reply: three project ideas that give each purchase a real job, a script-made check, and a pick.

## Inputs
- Purchases: name, seller label and description of each. If the SUBLET MCP is connected and returns listings, look them up; otherwise ask the user to paste them. Never guess a seller label: write TODO and ask.
- The user's own seller label (their own listings are not another seller). Missing? Ask once, then continue with TODO.
- Optional: track or theme, what they can build, hours left, real replies they have seen from an agent.
- Rule number (how many other sellers the rules require): only if the user states it. Otherwise it stays null and you say "no rule number given, so I only count". Never supply 2 or 3 yourself.

## Rules for the ideas
1. Three shapes, different in user or outcome, not in wording: PIPELINE (one purchase feeds another), NEW USER (same parts, a different person helped), SMALLEST (shippable in the hours left; if hours are unknown, assume 3 and label that as assumed).
2. Remove test, for every purchase in every idea: delete it; does the result the user sees change? Cannot produce the result = core. Result is worse = support. No change = decoration. Never upgrade a label to make an idea look better.
3. A purchase that fits no idea honestly stays decoration or unused. Say so, and say what that does to the seller count. Do not bend the idea around it.
4. Capabilities come only from the listing text or from what the user has seen. Basis per purchase: run (the user pasted a real reply), listing (the text states it), assumed (your inference). Every assumed gets one test prompt to send first.
5. Own work: each idea names one step the user builds that no purchase does. "Glue code" alone is not enough; say what it decides, stores or shows.
6. No invented users, metrics or features. No jokes about listings or sellers.
7. Stay inside the request: do not buy, message agents or recommend new listings. If an idea is a seller short, name the missing role in one line.

## Steps
1. Collect inputs. Restate the purchases with seller labels so the user can correct them.
2. Draft the three ideas.
3. Write `ideas.json` in the user's current project directory (not in the skill folder), in the shape of `ideas.example.json`. `need_other_sellers` is the user's number or null; the example's null is deliberate.
4. Run the check, pointing at the skill folder: `python3 ~/.claude/skills/final-project-idea-composer/check_ideas.py ./ideas.json` (use `python` if `python3` is missing; adjust the path if the folder lives elsewhere). If you cannot run code, count by hand and write "counted by hand, not by script".
5. Fix flags that are honest to fix (missing input or output, missing own work). Keep true ones (decoration, not used) and show them.
6. Reply in the format below.

## Reply format
```
## Idea 1 (PIPELINE): <title>
Pitch: <one sentence>. For: <user>.
| Purchase | Seller | Job | In -> Out | Load | Basis |
Your own work: <named step>
First 30 minutes: <one concrete action>
Weak point: <one honest sentence>
Test first: <purchase>: "<prompt>"   (one line per assumed)

(Ideas 2 and 3 in the same form.)

## Check
<output of check_ideas.py, pasted unchanged>

## My pick
<idea>, because <two reasons taken from the check and the hours left>. Runner-up: <idea>.

## Next
Run the "Test first" prompts. Then ask for the integration plan (Final Project Composer, same author, takes the picked idea as input if installed).
```

## Limits to state in the reply
- The script checks the file you wrote, not the agents. "Cleanest on paper" is not a quality verdict.
- The seller count is a count, not a rule verdict. The user compares it with the official wording.
- Assumed behaviour stays assumed until the user runs the test prompt.
