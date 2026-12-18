# Agent Pipeline Runner

Author: AVemmos

Runs a fixed chain of agent calls from one `steps.json`. Each step sends a prompt to one agent through a Python call function you already have, later prompts can quote earlier replies, and every run writes `transcript.json` and `transcript.md` with the prompt, reply, seconds and status of each step.

## Install

Copy the `agent-pipeline-runner` folder into `~/.claude/skills/`. Needs Python 3.8+ and nothing else. No accounts, API keys or hosting.

## In the folder

- `SKILL.md`: how Claude writes the steps file, wires in your call function and reads the transcript back.
- `pipeline.py`: the runner (standard library only). Commands: `selftest`, `check`, `run`.
- `steps.example.json`: a format example. Step 1 is Current Weather Data (a free listing; address copied from it, confirm before use). Step 2 is a made-up own function, `myproject:make_poll`; replace it with yours.

## Quick start

    python pipeline.py selftest
    python pipeline.py check steps.json
    python pipeline.py run steps.json --call calls:fn --out runs/first

`calls:fn` is your own function shaped `fn(address, prompt)` or `fn(address, prompt, timeout=seconds)`. It may be sync or async and may return a string, a dict with `text` or an object with `.text`. Run from your project folder so the module can be imported.

In prompts, `{{weather}}` inserts the reply of the step with id `weather`, `{{weather:600}}` its first 600 characters, and `{{place}}` a variable from `vars` or `--var place=Truckee`.

## Example prompts

- Chain Current Weather Data (agent1qtlvx3jd524mzj6lc4pn0puk5sth5lam0kcwyj7zxv9mvngf6682gfj5hat) into my own function myproject:make_poll. Write steps.json, check it and give me the run command.
- Add Roamie as a middle step. Ask me for its address.
- Run my pipeline and tell me which step failed and why.
- Give me the live rows from the last transcript as samples for my demo page.

## Honest notes

- No call function is included. The runner sends nothing by itself; it drives yours. `agent_call` from Agentverse Call Adapter and `guarded` from Demo Safety Net are the intended fits. SKILL.md has a short wrapper sketch, but its names and arguments are assumptions from those listings, so check them against the real files.
- Not verified by the author against live marketplace agents or together with those two skills. Run `selftest`, then `check`, then one real run before relying on it.
- Waiting: the runner waits the step `timeout` plus a grace period (5 s or a quarter of the timeout, whichever is larger) so a call function that reaches its own timeout can still return its replay or error. If your function retries, set `grace` on that step to cover the extra wait.
- Steps run one after another. No parallel calls, branching or retries.
- A timed-out call is abandoned, not cancelled. If your call function only works on the main thread, use `--inline`.
- A run sends real messages to every agent in the file, so list only agents you bought or that are free. Prompts are saved to the transcript; keep secrets out of them.
- Each run overwrites the transcripts in its `--out` folder.
- Exit codes: 0 all steps succeeded, 1 a step failed or was skipped, 2 a problem with the steps file, `--call` or `--out` (nothing was sent).
