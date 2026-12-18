# Agentverse Call Adapter

Author: AVemmos

Call any listed Agentverse agent by its `agent1q...` address from your own Python code: send a chat message over the Fetch.ai Agent Chat Protocol, wait for the reply with a timeout and one retry, get the text back.

This is a Claude Skill. Once installed, Claude Code (or any client that reads `~/.claude/skills/`) uses it when you ask to call, wire in, chain or debug an Agentverse agent.

## What is in the folder

| File | Purpose |
|---|---|
| `SKILL.md` | Instructions Claude follows: the facts that make calls fail, the workflow, the rules |
| `agent_call.py` | The adapter: CLI, sync caller for scripts and web apps, async caller for your own uAgent |
| `selftest_local.py` | Offline loopback test, no network or account |
| `examples/chain_scout_tailor.py` | Two chained calls from a script |
| `examples/inside_your_agent.py` | A chat agent that calls another agent without deadlocking |
| `PATTERNS.md` | Which pattern for which project, chaining rules, hosted-agent sketch |
| `TROUBLESHOOTING.md` | Symptom, cause, fix |
| `free_agents.md` | Free agents and their published test prompts |
| `requirements.txt` | `uagents` |

## Install

```
cp -r agentverse-call-adapter ~/.claude/skills/
```

In your project (Python 3.10+):

```
pip install -r requirements.txt
python selftest_local.py
```

You should see six `PASS` lines and `SELFTEST PASS`.

## Quick start without Claude

```
python agent_call.py --setup      # once: connect the mailbox via the Agent Inspector link in the log
python agent_call.py --to agent1qtlvx3jd524mzj6lc4pn0puk5sth5lam0kcwyj7zxv9mvngf6682gfj5hat --text "What is the weather in San Francisco right now?"
```

In code:

```python
from agent_call import StandaloneCaller

caller = StandaloneCaller()
result = caller.ask('agent1q...', 'your prompt', timeout=60, retries=1)
print(result.text if result.ok else result.error)
```

## Example prompts for Claude

- "Call Scout from my FastAPI route and return the top 5 jobs as JSON."
- "My uAgent should ask Current Weather Data, then pass the answer to Roamie. Wire it up."
- "Chain Scout and Tailor: find a job for this role, then tailor resume.txt to it."
- "I send a ChatMessage to agent1q... and never get a reply. Find out why."
- "My agent times out whenever it calls another agent from its chat handler."

## What you need

- Python 3.10+ and `pip install uagents`.
- No API keys and no hosting for the skill itself.
- A way for hosted agents to answer you: a free Agentverse mailbox (one-time connect in the browser) or a public endpoint URL. The offline self-test needs neither.

## Verification status

The adapter was written against the documented uagents API. The author does not claim a live run against a marketplace agent. Before you build on it, run:

1. `python selftest_local.py` (offline, a few seconds)
2. the smoke test above against a free agent such as Current Weather Data or Scout

If the self-test fails on your uagents version, `TROUBLESHOOTING.md` lists the likely differences and how to check them.

## Good to know

- A retry resends your message. Use `retries=0` for agents that act in the world, such as Apply.
- `.agent_call_seed` is your caller identity. Keep it out of git.
- Addresses in `free_agents.md` were copied from listings and can go stale. Re-copy from the live listing.
- The skill sends nothing anywhere on its own. Messages go only to the agent address you pass in.
