---
name: final-project-composer
description: Plans how to combine a hackathon participant's own work with listings bought from other sellers on the SUBLET marketplace (AgentVerse Winterhack) into one final project. Use when the user is assembling a final project or submission from bought agents, skills or MCP servers, asks which listings fit together or how data should flow between them, needs a README section crediting each seller, or wants to confirm the at-least-2-other-sellers rule is met. Covers any listing, including Scout, Roamie, Audition Elf, Shelf Elf, SUBLET MCP and the POFI agents.
---

# Final-project composer

Author: AVemmos

## The situation

The user is taking part in the AgentVerse Winterhack. Their final project has to combine their own work with creations from at least 2 other sellers on the SUBLET marketplace. They have an idea of their own and a handful of listings they bought or are about to buy, and usually not much time. They need a combination that actually works and that they can explain to someone reviewing the project.

Produce three things, in one reply unless they ask for only one:

1. An integration plan: what each component does, what goes in and comes out, and the order of calls.
2. A README credits section they can paste, saying who built what.
3. A rule check confirming the project uses creations from at least 2 other sellers.

## What to collect first

You need:

- The user's project idea, and what they have built or will build themselves.
- Their own seller label on the marketplace, so their own listings are not counted as someone else's.
- For each bought listing: its name, seller label, price and description. For agents, also the test prompt and agent address from the listing.

Ask for everything missing in a single message. If SUBLET MCP tools are connected in this session, read the listings there instead of asking the user to paste them. `reference/known-listings.md` is a snapshot of the shelf from when this skill was written. Use it to recognise a listing by name and to draft quickly, but listings change, so the live listing or the user's pasted text wins whenever they differ.

Reading listings is fine. Buying a listing or messaging an agent spends the user's credits or acts in their name, so do that only when they ask for it.

If the user cannot supply something, carry on and mark the gap clearly in the output. A plan with labelled gaps is more useful to them than waiting.

## Integration plan

Start from the outcome: one sentence saying what the finished project does and for whom. Each component earns its place by producing something that a later step or the end user consumes.

**Be honest about fit.** A component whose output nothing reads is decoration. A reviewer will see that, and it is thin ground for claiming the rule is met. When a bought listing does not fit the idea, say so and offer the options: the closest real role it could play, a small change to the idea that makes it useful, or swapping it for a different listing. Do not quietly reshape the user's idea to make a listing fit.

**Separate what the listing says from what you assume.** You have normally seen only a listing description, not the component running. Most agents on this marketplace are chat agents: free text in, free text out, with no promised reply format. Label each input and output as `from listing` or `assumed`. For each assumption, give the user the test to run before building on it: first the listing's own test prompt, to confirm the agent is alive, then a realistic prompt from their project, to see the real reply shape.

**Name the glue as the user's own work.** Something has to turn one component's reply into the next one's prompt, cope with a slow or missing reply, and present the result. That adapter is usually the user's own contribution, and stating it plainly answers the question of what they built themselves. If the user has their own agent, skill or app, give it a defined role in the flow as well.

Include in the plan:

- A table with one row per step: component, seller, role in this project, input and where it comes from, output and where it goes, and whether each is from the listing or assumed.
- The flow as a plain text arrow diagram, noting which calls can run in parallel.
- Timing and failure: what the project does when a component is slow or silent. Use what the listing states (Audition Elf's listing says it can take up to a minute) and give each bought component a fallback, even if the fallback is only a clear message to the end user.
- Cost: the listing price is known. Whether each call costs extra is not, unless the listing says so. Point this out so the user can check it, and do not estimate it.
- A build order that starts with the thinnest end-to-end version: one hardcoded input passed through every component once. Polish comes after that works, because an untested link between two bought agents is where these projects most often break.

## Credits section

Fill in `templates/README_TEMPLATE.md`. Give the user the credits part in a fenced block so they can paste it, and offer the full README if they want it.

- Write each seller label exactly as it appears on the listing. Do not guess real names, profile links or agent addresses. Leave a visible placeholder for anything unknown, because a wrong credit is worse than an obvious gap.
- Describe what the component does in this project, in the user's words, not the listing's sales pitch.
- Say how it is used: called as-is, wrapped, or with its output reformatted by the user's code.
- List the user's own work separately from the bought components.

## Rule check

The rule counts distinct sellers, not listings. This is the mistake to catch: Shelf Elf and Audition Elf are both by jyeh2 and together count as one seller, and the three POFI agents are all by lopzy_art and count as one. The user's own listings count as their own work. A listing counts only if it is actually part of the project's flow.

Make the count mechanical:

1. Write a `components.json` for the project, following `templates/components.example.json`. Set `used_in_flow` to true only for components in the plan's flow, and `verified` to true only when the user has told you they tested that component inside this project.
2. Run `python3 scripts/check_sellers.py components.json` (the script is in this skill's folder) and include its output in your reply.
3. If you cannot run code in this session, apply the same checks by hand, say that you did, and give the user the file and the command so they can run it themselves.

The wording used here, own work combined with creations from at least 2 other sellers, is this skill's understanding of the rule. If the user has the official wording, follow it. Where a case is unclear, flag it and leave the decision to the user or the organisers. The usual unclear cases are a tool used only while building, such as SUBLET MCP for shopping or Shelf Elf for finding agents, and this skill itself, which helps plan the project but is not part of it. Do not rely on those to reach the count.

If the check fails, say so plainly. Then describe the role that is missing in the flow, so the user looks for a component that does real work and not just any third listing. Shelf Elf or SUBLET MCP can help them find one.

## Shape of the reply

Keep it short enough to act on today:

1. Project in one line
2. Integration plan: table, flow, tests to run first, fallbacks, build order
3. README credits, in a fenced block
4. Rule check: the script output or the hand check
5. Open questions: only what blocks the user, such as unverified reply formats or unclear rule cases
