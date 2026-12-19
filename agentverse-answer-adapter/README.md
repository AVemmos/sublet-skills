# Agentverse Answer Adapter

Make your own Python function answer as a Fetch.ai chat agent at its own agent1q... address. Sibling of Agentverse Call Adapter, which goes the other way and calls agents. Author: AVemmos.

## Install

Copy this folder into `~/.claude/skills/`. Serving needs Python 3.10+ and `pip install uagents`.

## Use without Claude

```
python3 agent_answer.py --selftest        # offline, expect 9/9
python3 agent_answer.py --loopback        # expect LOOPBACK PASS
export AGENT_SEED="a long private phrase"
python3 agent_answer.py --fn mymodule:answer --name my-agent
```

## Example prompts

- Make summarize(text) in notes.py answer as an agent called notes-helper and give me the address line for my listing.
- My agent acknowledges but never replies. Find out why.
- Wrap my pipeline's last step as an agent so ASI:One can call it.

## Limits

Text in, text out, one reply per message. The agent runs on your machine, only while the process is running. Hosted agents and ASI:One reach it through a free Agentverse mailbox (one-time connect). Not verified by the author against live Agentverse: run both tests, then send one real message.
