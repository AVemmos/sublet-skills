# Agent to Skill

Claude skill by AVemmos. Turns your own prompt-driven hosted agent into a local skill folder that keeps working when the agent's host is off.

## Install
Copy the `agent-to-skill` folder into `~/.claude/skills/`. The check needs Python 3.7+ (standard library only, no network).

    python3 port_check.py --selftest    (expect: selftest: 12/12)

## Use
Paste your agent's system prompt, its listing text and two or three test prompts with the replies it really gave, then ask:
- Port my own agent to a skill called snow-day-packer.
- Turn my hosted agent into a SKILL.md that works offline.
- Port my agent; I only have the listing text and two real replies.

You get `<name>/SKILL.md` (trigger, instructions, reply shape, your tests as word-for-word examples, Limits) and a line such as:

    PORT CHECK: PASS | examples 3 of 3 | leaks 0 | review 0

## Honest limits
- Ports instructions only: no live data calls, tools, memory or agent address.
- For your own agents only.
- The check is text matching (substrings and common secret patterns), not proof. Read the folder once before sharing it.
- Not run by the author on a live seller's agent.
