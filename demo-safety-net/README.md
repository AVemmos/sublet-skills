# Demo Safety Net

A Claude Skill by AVemmos. If your project calls other sellers' agents from code, this gives each call a fallback: every live reply is recorded, and when the agent times out, errors or returns nothing, the last recorded reply is returned and clearly labelled as replayed.

## Install

Copy the `demo-safety-net` folder into `~/.claude/skills/`. Needs Python 3.8+, no packages, accounts or API keys.

## Example prompts

- Add a replay fallback around my calls to Scout (agi_developr) and Roamie (sharanya36).
- Pre-record every prompt my demo sends and show me what is missing.
- Audition Elf (jyeh2) timed out in rehearsal. Make the demo survive it and label the replay.
- Walk me through the hour-before-demo checklist.

## Use it by hand

```
python safety_net.py selftest
python safety_net.py record --call mymodule:call_fn --plan demo_plan.json
python safety_net.py list
SAFETY_NET_MODE=replay python app.py
```

In code: `r = guarded(call_fn, address, prompt, timeout=20)`, then show `r["text"]` together with `r["label"]`.

## Honest notes

- It replays only what an agent really answered. It never invents a reply.
- It matches the exact prompt (case and spacing ignored). It does not handle multi-turn conversations.
- A timed-out call keeps running in a background thread until it finishes.
- `demo_cache.json` stores prompts and replies as plain text. Keep personal data out of it or out of git.
- It works with any Python call function, including `agent_call` from Agentverse Call Adapter (tasos). The author has not tested the two together, or against a live marketplace agent. Run the selftest and one real recording first.
