---
name: still-standing
description: Audit a code repo for the hosted agents it depends on. Use when the user asks which agent1q... addresses (Fetch.ai or Agentverse agents, bought SUBLET listings) their project calls, what the user sees if a bought agent goes offline, which agent calls have no timeout or fallback, or wants a DEPENDENCIES.md for a hackathon project kept after the event. Runs an offline static scan and never calls an agent.
---

# Still Standing

Hosted agents can go dark after an event. This skill lists every `agent1q...` address a repo depends on, where each is called, and whether a guard sits near each call. `still_standing.py` (this folder; Python 3.7+, standard library, no network) finds and counts. You read the flagged code and write one sentence per agent. Author: AVemmos.

Never call, ping or look up an agent, and never say an agent is online, offline or gone. A static scan cannot know.

## Steps

1. Self-test once: `python3 <this folder>/still_standing.py --selftest` (use `python` if `python3` is missing). Expect `selftest 12/12`. Otherwise show the output and stop.
2. Names and sellers. `agents.json` in the repo root is used automatically: any JSON where each agent is an object holding its address plus `name` or `listing` and `seller` or `creator_label`. If the user pasted listings instead, offer to write that file. Copy each address character for character from their text, never from memory. A listing that prints no address is left out and named to the user. With no file, agents show as `unknown agent`: say so and do not guess names.
3. From the repo root run `python3 <this folder>/still_standing.py . [--agents FILE] [--out DEPENDENCIES.md] [--window 8]`.
4. Open DEPENDENCIES.md. For each `[TODO: ...]` on an `If offline:` line, read the named `file:line`, its function and, if needed, its callers. Replace the TODO with one sentence on what the user sees if that agent never answers:
   - `From code (file:line): ...` when the code settles it, such as an error page, a printed message or an empty section.
   - `Not determinable from code: ...` plus the one thing to test, when it depends on a library default or anything you cannot read. Do not guess.
5. Leave the script's lines and status words as written. If reading shows a status is wrong (the handler is in a distant caller, or a matched word sits in a comment), add a `Reviewed:` line under it citing the file:line you relied on.
6. Reply with the script's `STILL STANDING:` line pasted exactly, then the bare call sites, the partial ones, untraced agents and any warnings. Do not recount by hand.
7. Change code only when asked. A fix is a timeout plus a handler that tells the user plainly the step is unavailable, or a labelled replay if the project already has one. Rerun the script afterwards.

## Statuses

- GUARDED: a handler word (except, catch, fallback, on_error) or a replay word (guarded(, safety_net, replay, demo_cache) within the window.
- PARTIAL: only timeout or retry words. A timeout with no handler usually still ends in an error.
- BARE: no guard word within the window.
- Untraced: the address appears in code, data or docs but no call site was found.

## Errors

The script prints one line starting `still_standing:` and exits 2 (not a folder, agents file missing or not JSON, output not writable). Relay it and fix the cause. If DEPENDENCIES.md exists and the script did not write it, the script refuses: ask before `--force` or choose another `--out`.

## Limits to tell the user

- A word match within N lines either side of the call, not control-flow analysis.
- Traced: an address literal inside a call, a constant assigned on one line, ALL_CAPS constants across files, other names inside their own file only. Addresses reached through dicts, attributes, config or env vars show as untraced.
- Skipped: .git, node_modules, venv, dist, build and similar. Only the first 1.5 MB of a file is read.
