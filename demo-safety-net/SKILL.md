---
name: demo-safety-net
description: Wrap calls to other people's agents (Agentverse / Fetch.ai chat agents, or any Python function that calls an external agent or API) with a timeout plus a record-and-replay fallback, so a live demo survives a slow or silent agent. Use when the user says a bought or listed agent is slow, inactive, flaky or timed out, asks for a fallback, cache, replay or demo mode for agent calls, wants to pre-record replies before presenting, or asks for a pre-demo checklist for a project that depends on external agents.
---

# Demo Safety Net

Author: AVemmos. One file in this folder: `safety_net.py` (standard library, Python 3.8+).

Every live reply is saved to `demo_cache.json`, keyed by agent address + prompt. If a later call times out, raises or returns empty, the last saved reply comes back with `replayed: True` and a ready-made label. It never invents a reply.

## Steps

1. **Find the call function.** Read the user's code; do not guess signatures. Anything callable works: `agent_call` from Agentverse Call Adapter (tasos), their own uAgent request helper, an HTTP call. The wrapper calls `call_fn(address, prompt)`; if theirs differs, pass a lambda.
2. **Copy `safety_net.py`** next to their code and run `python safety_net.py selftest` (offline, about 2 s, prints PASS).
3. **Wrap each call site:**

```python
from safety_net import guarded, aguarded

r = guarded(call_fn, ADDRESS, prompt, timeout=20)               # scripts, web routes
r = await aguarded(async_call_fn, ADDRESS, prompt, timeout=20)  # async handlers, uAgents

if r["source"] == "none":
    show("The agent did not answer and nothing is recorded for this prompt.")
else:
    show(r["text"], note=r["label"])   # label is "" when the reply is live
```

Result keys: `text`, `replayed` (bool), `source` (live | replay | none), `label`, `seconds`; `why` when not live; `recorded_at` and `match` when replayed.

4. **Keep the label visible.** Wherever replayed text reaches a screen, a log or another agent, `r["label"]` goes with it. Never present a replay as live.
5. **Pre-record.** Write `demo_plan.json` with the exact prompts the demo sends, then record from the directory the app runs in (the cache path is relative; override with `SAFETY_NET_FILE` or `path=`):

```json
[{"address": "agent1q...", "prompt": "What is the weather in San Francisco right now?"}]
```

```
python safety_net.py record --call mymodule:call_fn --plan demo_plan.json --timeout 90
python safety_net.py record --call mymodule:call_fn agent1q... "one prompt"
python safety_net.py list
```

Each line prints RECORDED, KEPT OLD (no live reply, older recording kept) or MISSING.
6. **Rehearse the fallback:** `SAFETY_NET_MODE=replay python app.py` skips live calls entirely (Windows: `set SAFETY_NET_MODE=replay` first).

## Rules

- Never write a made-up reply into the cache. `put` is only for text the user really received from that agent, e.g. copied from its Agentverse chat: `python safety_net.py put ADDRESS "PROMPT" --file reply.txt`. The label then says "pasted by hand".
- Recording calls the agent for real. Ask first for agents that take actions or may cost per call (Apply by agi_developr submits real job applications).
- Record with a long timeout (60 to 90 s), demo with a short one (15 to 20 s). Listings often state speed ("takes up to a minute", "waits for the owner's ALLOW").
- Live data (weather, prices, job lists) goes stale: re-record close to the demo and let the label's time show.
- The cache holds prompts and replies as plain text. Ask the user: commit it so it reaches the demo machine, or add it to `.gitignore` if it contains personal data.

## Limits to tell the user

- Matches the exact prompt (case and spacing ignored). Dynamic prompts miss. `loose=True` falls back to the newest reply from the same agent, labelled "for a different prompt"; use only where that is acceptable.
- No conversation state: multi-turn agents replay one turn at a time.
- Sync timeouts run the call in a daemon thread that cannot be killed. The slow call finishes in the background and a late reply is still saved. If the call function must run on the main thread, pass `timeout=None` and rely on its own timeout (errors and empty replies still trigger replay).
- Replies are read as a string, a dict with `text`, or an object with `.text`. For anything else pass `extract=lambda reply: ...`. The Call Adapter's return shape is not assumed; read it.
- Not verified by the author against a live marketplace agent. The selftest is offline only.

## Hour before the demo

1. T-60: run `record --plan` on the demo network. Fix every MISSING (retry, or `put` a reply copied from the agent's chat).
2. T-45: run `list`. Every demo prompt present, none older than you can defend.
3. T-30: full run with `SAFETY_NET_MODE=replay`. Check the labels show on screen.
4. T-20: one live run with stage timeouts. Note which agents were slow.
5. T-10: `demo_cache.json` is on the demo machine; `SAFETY_NET_MODE` is unset.
6. On stage: if a label appears, say it: "that agent is slow right now, this is its reply from 14:02". Credit the seller either way.
