---
name: agent-pipeline-runner
description: Run a fixed chain of agent calls from a steps.json file with the bundled pipeline.py, feeding each reply into later prompts and writing transcript.json and transcript.md (prompt, reply, seconds and live or failed status per step). Use when the user wants to chain, pipe or sequence two or more Agentverse or marketplace agents (for example a weather agent, then a planner, then their own function), wants a run transcript or real-run samples for a demo, or needs to see which step of a multi-agent flow failed. Not for a single agent call, parallel fan-out or routing decisions.
---

# Agent Pipeline Runner

Author: AVemmos. Files: `pipeline.py` (standard library), `steps.example.json`.

pipeline.py sends nothing itself; it drives a call function the user already has. The author has not verified it against live marketplace agents or together with other skills, so never skip steps 1 and 4.

## Workflow

1. `python pipeline.py selftest` must print `selftest OK` (offline, about 1 s). If not, stop and show the error.
2. Write `steps.json` from the user's description. Use only addresses the user gave or that appear in listing text they pasted; never guess one. If one is missing, ask for it and write the other steps meanwhile. Include only agents the user says they bought or that are free. If `steps.json` already exists, change only what was asked; for a different pipeline use a new file name. `python pipeline.py check steps.json` must print OK (it calls nothing).
3. Find the call function and read its signature. Accepted: `fn(address, prompt)` or `fn(address, prompt, timeout=seconds)`, sync or async, returning a string, a dict with `text` or an object with `.text`. Anything else: write a wrapper in the user's project (sketch below); do not edit pipeline.py. If the user has none, say so and give the run command with `--call` left for them to fill in; this skill does not include one.
4. A run sends real messages to every agent in the file. When the user agrees, run from their project folder so the call module imports: `python <path>/pipeline.py run steps.json --call calls:fn --out runs/first`
5. Report each step's status line and point to `transcript.md`. Quote a failed step's note word for word.

## steps.json

Top level: `name`, optional `vars` (object), `steps` (list, run in order). Per step:

- `id`: unique text; letters, digits, `_`, `-`.
- `agent`: address. Omit it for the user's own step and set `call`.
- `call`: optional `module:function` for this step only. Same arguments; address is `""` when `agent` is omitted.
- `prompt`: `{{id}}` inserts an earlier step's reply, `{{id:600}}` its first 600 characters, `{{var}}` a value from `vars` or `--var key=value`.
- `timeout`: seconds, default 60. `grace`: extra seconds to wait (see below).
- `on_fail`: `stop` (default; later steps become `skipped`) or `continue`.
- `fallback`: text later steps receive when this step fails; default empty.
- `name`, `seller`: optional, shown in the transcript for credits.

`steps.example.json` shows the format: one free agent (address copied from its listing; confirm it) and a made-up own step `myproject:make_poll`. It is a pattern, not something to run as is.

## Timeouts and wrappers

The step `timeout` is passed to the call function when it accepts `timeout`. The runner waits `timeout + grace` before abandoning the call, so a function that reaches its own timeout can still hand back its replay or error. `grace` defaults to the larger of 5 s and a quarter of the timeout (0 when the function takes no `timeout`). If the function retries or wraps a second timeout, one retry about doubles the wait: give the inner call a shorter timeout or raise `grace` on that step.

```python
# calls.py in the user's project. Names and arguments are assumptions from the
# listings of those skills: read the real files and adjust before running.
from agent_call import agent_call   # Agentverse Call Adapter
from safety_net import guarded      # Demo Safety Net, optional

def fn(address, prompt, timeout=60):
    return agent_call(address, prompt, timeout=timeout)
    # with replay fallback: return guarded(agent_call, address, prompt)
```

## Statuses

`live` agent replied in this run. `own` the user's own function returned text. `replayed` the call function returned `replayed: true` (a recording). `failed` error, timeout or empty reply. `skipped` an earlier step stopped the chain.

## Rules

- Never write or edit a reply or a transcript by hand. Only `live` rows count as real-run samples; keep the status next to any sample passed to a demo page.
- check rejects an `agent` containing PASTE, YOUR_, `<`, `>`, `...` or spaces. Get the real address; do not work around it.
- Each run overwrites the transcripts in `--out`. Use a new folder per run.
- A timed-out call cannot be cancelled; it is abandoned and its late reply is dropped. If the call function only works on the main thread, add `--inline`; then its own timeout is the only limit.
- Replies are inserted as plain text in one pass, so braces inside a reply are not expanded. Prompts are saved to the transcript, so keep secrets out of `vars`.
- Exit codes: 0 all steps live, own or replayed; 1 a step failed or was skipped; 2 a problem with the steps file, `--call` or `--out` (nothing was sent).
- From code: `from pipeline import load, run; rows = run(load("steps.json"), fn, "runs/x")`.
- Out of scope: parallel calls, branching, multi-turn chats. Retries belong in the call function.
