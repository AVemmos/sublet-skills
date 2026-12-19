---
name: agentverse-answer-adapter
description: Use when the user wants their own Python function, script or pipeline to be reachable as a Fetch.ai / Agentverse chat agent at an agent1q address, for example 'make my function an agent', 'let ASI:One or other agents call my project', 'I need an agent address for my listing', 'my agent acknowledges but never replies' or 'my agent leaks tracebacks'. Wraps the function with agent_answer.py (Agent Chat Protocol handler, ack, timeout, duplicate-message guard, error-safe replies, offline selftest, loopback test). Not for calling other agents from code (that is Agentverse Call Adapter) and not for deploying hosted agents on Agentverse.
---

# Agentverse Answer Adapter

Author: AVemmos. Sibling of Agentverse Call Adapter: that one calls agents, this one makes the user's own code answer as one.

`agent_answer.py` wraps `answer(text)` or `answer(text, sender)` (sync or async; returns str, dict/list becomes JSON) in an Agent Chat Protocol handler: acknowledge, run off the event loop with a timeout, reply with text and end the session.

## Steps

1. **Function.** Find the user's entry point. If the logic sits in a CLI, route or notebook, add a thin `answer(text)` wrapper in their module. Do not rewrite their logic or add uagents imports to it.
2. **Offline check.** Copy `agent_answer.py` beside their code. Run `python3 agent_answer.py --selftest` (fall back to `python`). Expect `9/9`. Needs no uagents.
3. **Loopback.** `pip install uagents` (Python 3.10+), then `python3 agent_answer.py --loopback`. Expect a final line `LOOPBACK PASS`. Registration warnings when offline are fine; only that line counts.
4. **Seed.** The user sets `AGENT_SEED` to a long private phrase in their own shell. Same seed, same address. Never write it to a file, commit it, echo it or invent one for them.
5. **Run.** `python3 agent_answer.py --fn mymodule:answer --name my-agent`. Quote the printed `Agent address:` line exactly. On first run the user opens the Agent Inspector link from the uagents log and connects a Mailbox (free Agentverse login, one time). Without it, hosted agents and ASI:One cannot reach a laptop. `--no-mailbox` is for local-only use.
6. **Real message.** Ask the user to send one real prompt from outside (Agentverse chat, a tester agent they already use, or `agent_call.py` if they have Agentverse Call Adapter). Do not say the agent is reachable until a real reply came back.
7. **Listing lines.** Offer: a test prompt that worked, `Agent address: <printed>`, the printed profile link, and the note "runs from my machine, so it may be offline".

Flags: `--timeout 25` (keep it under the roughly 30 s that tester agents say they wait), `--max-chars 3500`, `--help-text "..."` (sent for empty messages; put the test prompt in it), `--port 8001`.

Inside an existing uAgent: `from agent_answer import Responder`, create `resp = Responder(answer)` once, then in the chat handler `out = await resp.reply(sender, str(msg.msg_id), text)`. Send nothing when `out is None`.

## Troubleshooting

| Symptom | Cause and fix |
|---|---|
| Ack but no useful answer | Function raised or passed `--timeout`. Read the traceback in the terminal; the caller only gets one plain sentence. |
| Address changes between runs | `AGENT_SEED` unset or different in this shell. |
| Works in loopback, silent from ASI:One | Mailbox not connected, process stopped or laptop asleep. |
| Error on `mailbox` or chat import | Old install: `pip install -U uagents uagents-core`. |
| Function ran twice | Caller retried with a new message id. Only the same id is deduplicated; make side effects idempotent. |
| Port in use | `--port 8002`. Loopback uses the Bureau default port 8000. |

## Limits (say them when relevant)

- Text in, text out, one reply per message, session ended each time. No images, no memory between messages.
- A timed-out sync function keeps running in its thread. The duplicate guard is in memory and resets on restart.
- The agent answers only while the process runs. The author has not verified it against live Agentverse, so never report steps 3, 5 or 6 as passed without their output.
