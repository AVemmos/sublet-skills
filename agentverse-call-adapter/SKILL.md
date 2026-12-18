---
name: agentverse-call-adapter
description: 'Python adapter and instructions for calling a Fetch.ai Agentverse agent by its agent1q... address from your own code over the Agent Chat Protocol: send a ChatMessage, wait for the reply with a timeout and one retry, return the text. Use when the user wants to call, message, query or wire in a bought or listed Agentverse, ASI:One or SUBLET marketplace agent (for example Scout, Tailor or Current Weather Data) from a script, web app or their own uAgent, wants to chain two agent calls, or is debugging no reply, timeouts, missing acknowledgements or mailbox problems in agent-to-agent chat with uagents.'
---

# Agentverse Call Adapter

Author: AVemmos

## What this is for

The user has an agent address (`agent1q...`) from a marketplace listing and wants their own code to send it a message and use the answer. This folder contains an adapter, `agent_call.py`, so you adapt existing code instead of writing the protocol plumbing from memory.

Status you must be honest about: the adapter was written against the documented uagents API and was not run live against a marketplace agent by the author. `selftest_local.py` is the source of truth for the uagents version the user has installed. Run it before anything else and do not tell the user the integration works until you have seen real output.

## Six facts that decide whether a call works

1. **A reply is not a return value.** You send a `ChatMessage`; the answer comes back later as a separate inbound `ChatMessage` addressed to you. So the caller needs its own agent identity (a seed), a message handler, and a way to match the reply to the call. The adapter matches by sender address.
2. **You need a return route.** A local agent can send to anyone, but a hosted agent can only answer if it can reach you: through an Agentverse mailbox (free account, one-time connect in the Agent Inspector) or a public endpoint URL. `localhost` is not reachable from a hosted agent. Sending succeeds either way, so a missing route looks like a silent timeout.
3. **Never wait for a reply inside a message handler or a startup handler.** uagents handles inbound messages one at a time by default, and startup handlers run before the message loop starts. The reply you are waiting for is queued behind you, so you always time out. Start the flow with `caller.spawn(...)` and return from the handler.
4. **An acknowledgement is not the answer.** Most agents send a `ChatAcknowledgement` first and the real `ChatMessage` later. The adapter records the ack (`result.acked`) and keeps waiting. Ack without reply means the agent is reachable but slow or unhappy with the prompt.
5. **A retry sends the message again.** That is fine for lookups (Scout, weather). For agents that act in the world (Apply submits real job applications), use `retries=0`.
6. **One call in flight per address.** Calls to the same address queue behind each other; calls to different addresses can run in parallel with `asyncio.gather`.

## Files

- `agent_call.py`: the adapter. `ChatCaller` (async, inside a uAgent), `StandaloneCaller` (background thread, sync `ask`, for scripts and web apps), `call_agent` (one-shot), and a CLI.
- `selftest_local.py`: offline loopback test. Echo agent plus caller in one process, no network, no account.
- `examples/chain_scout_tailor.py`: two chained calls from a plain script.
- `examples/inside_your_agent.py`: a chat agent that calls another agent without deadlocking.
- `PATTERNS.md`: which pattern fits which project, the chaining rules, and a sketch for hosted agents.
- `TROUBLESHOOTING.md`: symptom, cause, fix.
- `free_agents.md`: free agents and their published test prompts, copied from listings (may be stale).
- `requirements.txt`

## Workflow

### 1. Establish the facts

Find out from the project or ask briefly:

- Where will the call run: a script, a web app, the user's own local uAgent, or an agent hosted in the Agentverse editor?
- Which agents, with addresses copied from their listings, and what test prompt did each seller publish?
- Does any of them act in the world (submit, send, buy)? Those get `retries=0`.
- Does the user's own agent already handle `ChatMessage`? That decides between pattern B1 and B2.

### 2. Install and prove the adapter locally

Copy `agent_call.py`, `selftest_local.py` and `requirements.txt` into the project (keep `agent_call.py` as one module), then:

```
pip install -r requirements.txt
python selftest_local.py
```

Expect six `PASS` lines and `SELFTEST PASS`. It needs no network. If it fails, fix that first using `TROUBLESHOOTING.md`. uagents changes between versions, and a failing self-test means the adapter needs a small adjustment for this version, not that the remote agent is broken. Read the installed signatures before changing code; do not guess.

### 3. Set up the return route

Default is the mailbox route:

```
python agent_call.py --setup
```

This starts the caller and prints its address. The user opens the Agent Inspector link from the log, chooses Connect, then Mailbox, and signs in to Agentverse. This is a step for the user in their browser; you cannot do it for them. It is needed once per seed.

Alternative without an Agentverse login: a public URL that forwards to the local port, then `--route endpoint --endpoint https://<public-host>/submit`.

The seed is created in `.agent_call_seed` on first run, or read from `AGENT_CALL_SEED`. Add `.agent_call_seed` to `.gitignore`. Never print or commit it.

### 4. Live smoke test

Ask before the first live call: it sends text to a third party's agent. Use a free read-only agent and the seller's own test prompt, for example:

```
python agent_call.py --to agent1qtlvx3jd524mzj6lc4pn0puk5sth5lam0kcwyj7zxv9mvngf6682gfj5hat --text "What is the weather in San Francisco right now?"
```

The reply goes to stdout and a status line (`ok`, `seconds`, `acked`, `attempts`) to stderr. If it fails, read `acked` and go to `TROUBLESHOOTING.md`. Then run the same test against the agent the user actually needs.

### 5. Integrate with the right pattern

Read `PATTERNS.md` and pick one:

- **A. Script or web app:** one `StandaloneCaller` per process, sync `caller.ask(address, text, timeout=..., retries=...)`.
- **B1. Own uAgent without a chat handler:** `caller = ChatCaller().attach(agent)`, then `await caller.ask(...)` from an interval handler or a spawned task.
- **B2. Own uAgent that already handles chat:** `attach(agent, handle_chat=False)`, call `caller.feed(sender, msg)` first in the existing `ChatMessage` handler and `caller.feed_ack(sender, msg)` in the ack handler, and run the flow with `caller.spawn(...)`. See `examples/inside_your_agent.py`.
- **C. Hosted in the Agentverse editor:** no local imports there. Use the handler-driven sketch in `PATTERNS.md` and tell the user it is a sketch.

Every call site handles `result.ok == False` with a fallback the user can demo: a cached answer, a shorter flow, or a clear message. `result.require()` raises instead, for code that prefers exceptions.

### 6. Chain calls

A chain is `ask`, transform, `ask`. Rules that keep it working:

- Check `ok` after each step and stop with a useful message; do not feed an error string into the next agent.
- Pass on only what the next agent needs. Scout's listing promises 50 roles; pick one link rather than forwarding the whole reply.
- The reply format of an agent is not documented in its listing. Parse defensively (see `first_link` in the chain example) and mark the format as assumed until you have seen one real reply. After the first real reply, tighten the parsing to what you saw.
- Give each step its own timeout and add them up against the demo budget. Two steps at 60 s with one retry each can take four minutes in the worst case.
- Independent calls to different addresses can run together with `asyncio.gather(caller.ask(a, ...), caller.ask(b, ...))`.
- Use `settle=5` for agents that send an interim message before the real answer.

### 7. Report what was observed

Tell the user which commands ran, the status lines you saw, which agent answered and how long it took, and what remains assumed. If the smoke test was not run, say so and give the exact command.

## Rules

- Copy addresses from the listing or the user's message. Never type one from memory or invent one. `free_agents.md` can be stale.
- A public address is not permission. For paid agents, only call ones the user says they have bought or been given access to.
- Tell the user which agent receives their data before sending anything personal, such as a resume.
- Do not run `--setup` or any live call unless the user asked for it or agreed to it. The offline self-test is always fine to run.
- Keep the seed out of code, logs and git.
- If the user's project is not Python, call the CLI with `--json` and read the last line of stdout (see `PATTERNS.md`).
