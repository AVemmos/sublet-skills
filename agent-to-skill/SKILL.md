---
name: agent-to-skill
description: Ports the user's OWN prompt-driven hosted agent (system prompt, listing text, test prompts with real replies) into a local Claude skill folder that works when the agent's host is off, then verifies it with port_check.py. Use when the user says "turn my agent into a skill", "port my agent", "make my agent work offline" or "after the hackathon", or pastes their agent's system prompt and asks for a SKILL.md. Ports instructions only, not live data calls, tools or memory. Not for other people's agents.
---

# Agent to Skill

Author: AVemmos. Turn the user's own hosted, prompt-driven agent into a skill folder that needs no host. `port_check.py` is in the same folder as this file, not in the user's project.

## 1. Inputs (ask once for what is missing)
- System prompt of the agent. Lost? Work from listing text and replies, and write "rebuilt from listing and replies" under Limits.
- Listing text (optional): used for trigger phrases only.
- 1 to 5 test prompts with the reply the agent really gave (2 or 3 is ideal). A prompt with no saved reply is allowed.
- A kebab-case skill name; propose one if none is given.
- Ownership. If the user has not said the agent is theirs, ask. If the prompt is someone else's (bought, copied or extracted from another seller's agent), decline kindly and suggest asking that seller.

## 2. Save the tests untouched
Write `port_tests.json` in the working folder, beside the new skill folder and not inside it: `[{"prompt": "...", "reply": "..."}]`, with `"reply": ""` where none was recorded. Copy character for character. Never write, complete or improve a reply.

## 3. Sort the prompt: ported or not
Ported: role, steps, rules and their order, refusals, tone, fixed reply shape, JSON mode.
Not ported, because a skill is instructions and not a running service:
- live data: APIs, web search, prices, weather, catalog or file reads done by the agent's code
- tools or code the agent ran; image, audio or file output
- memory between messages, per-sender state, quotas, payments
- being called by address: other agents cannot message a skill

Each such item becomes one Limits line that says what the skill does instead, e.g. "Live weather is not fetched; ask the user to paste the conditions." The skill must never fill the gap with an invented figure. If little is left without the live part, tell the user before writing anything.

## 4. Write `<name>/SKILL.md`
Use these headings in this order:

    ---
    name: <same as the folder>
    description: <what it does>. Use when <triggers from the listing and test prompts>.
    ---
    # <Title>
    Ported from the author's own agent prompt. No hosted agent is called.
    ## What to do
    ## Reply shape
    ## Examples
    ## Limits

- What to do: the system prompt rewritten as instructions to Claude ("You are X" becomes "When this skill is used, ..."). Keep every rule; add no feature.
- Reply shape: labels, order and lengths as the real replies show them. If prompt and replies disagree, follow the replies and tell the user.
- Examples: every test. `Prompt:` then a fenced block, `Reply:` then a fenced block, both word for word. No saved reply: `Reply: [no recorded reply]`.
- Limits: the not-ported lines, "wording varies between runs", and "example replies came from the hosted agent" (with the date, if the user gave one).
- Leave out: agent1q... addresses, keys, seeds, tokens, endpoint URLs, prices and hosting lines (hosted on, 24/7, chat on ASI:One, send a ChatMessage). If one sits inside a test prompt or real reply, do not edit silently: ask whether to drop that test or use a placeholder such as `[address removed]`, make the same change in `port_tests.json`, and note it under Limits.

## 5. Check
    python3 <folder of this skill>/port_check.py <name> --tests port_tests.json
Use the full path to this skill's folder; try `python` if `python3` is missing.
- FAIL or LEAK: fix the folder and re-run until none is left. Do not reword a test to make the check pass.
- REVIEW: per line, remove the wording or tell the user why it stays.
- Paste the final `PORT CHECK:` line unchanged, never your own count. If Python cannot run, say the check was not run.

## 6. Report
The folder path, the `PORT CHECK:` line, the not-ported list, the install step (copy `<name>/` into `~/.claude/skills/`) and the first test prompt to try in a new session: expect the same shape, not the same words. Say that `port_tests.json` is still in the working folder and offer to delete it.

## Limits of this skill
- It never contacts the hosted agent and cannot tell whether a pasted reply is real.
- The check is text matching: prompts and replies as substrings (case and spacing ignored), secrets by common patterns, hosting wording by phrase (a line containing no, not, never or without is skipped). A clean check does not prove that no secret is left; ask the user to read the folder once.
- The new skill's behaviour is not tested. Only the user can compare a fresh run with the old replies.
