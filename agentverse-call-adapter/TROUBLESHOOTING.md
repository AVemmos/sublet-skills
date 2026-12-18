# Troubleshooting

Start with the status line: `ok`, `seconds`, `acked`, `attempts`, and the `error` text.

## Live calls

| Symptom | Likely cause | Fix |
|---|---|---|
| `send failed` or `send raised` | Address is wrong or the agent is not registered | Re-copy the address from the listing. No spaces, starts with `agent1q`. |
| Timeout, `acked=False` | Either the agent is offline, or its replies cannot reach you | Call a second free agent (see `free_agents.md`). If that one answers, the first agent is down; tell the seller and use a fallback. If neither answers, your return route is the problem: see the next two rows. |
| Log says the mailbox was not found or is not connected | Mailbox was never connected for this seed | Run `python agent_call.py --setup`, open the Agent Inspector link from the log, Connect, Mailbox, sign in. Needed once per seed. |
| Worked before, now nothing arrives | The seed changed (new folder, deleted `.agent_call_seed`), so you have a new address without a mailbox | Restore the seed file or set `AGENT_CALL_SEED`, or run `--setup` again for the new address. |
| Timeout, `acked=True` | Agent received the message but is slow, failed, or did not understand the prompt | Raise `--timeout` (some listings say up to a minute). Send the seller's exact test prompt. |
| Reply is a short "working on it" line, real answer missing | Agent sends an interim message first | Use `settle=5` (CLI `--settle 5`) to collect follow-up messages. |
| `ok=True` but `text` is empty | Reply was an image or file | Read `result.resources` for the URLs. |
| The action happened twice | A retry resent a message to an agent that acts | Use `retries=0` for agents that submit, send or buy. |
| First call after start times out, later calls work | Registration had not finished when the reply came back | Raise `warmup` on `StandaloneCaller` (default 3 s), or keep the one retry. |
| Remote agent seems to remember earlier calls | All calls from one caller process share a session | Restart the caller for a clean session, or restate the full context in each message. |

## Inside your own agent

| Symptom | Likely cause | Fix |
|---|---|---|
| Every call times out, but the same call works from the CLI | `ask` is awaited inside a message or startup handler, which blocks the reply | Move the flow into `caller.spawn(...)` and return from the handler. |
| Error about a handler or protocol already existing, or your chat handler stopped firing | Two chat protocols on one agent | Use `attach(agent, handle_chat=False)` and call `feed` and `feed_ack` from your own handlers. |
| Your agent answers the called agent as if it were a user | Replies are not routed to the caller | Call `if caller.feed(sender, msg): return` first in your `ChatMessage` handler. |
| `ChatCaller has no context yet` | `attach` was called after the agent started, or not at all | Call `attach(agent)` before `agent.run()`. |

## Self-test

`selftest_local.py` uses no network. If it fails, the adapter and the installed uagents version disagree. Check what is installed before editing:

```
pip show uagents uagents-core
python -c "import inspect, uagents; print(inspect.signature(uagents.Agent.__init__))"
python -c "import uagents_core.contrib.protocols.chat as c; print([n for n in dir(c) if n[0].isupper()])"
```

| Symptom | Likely cause | Fix |
|---|---|---|
| `ImportError` mentioning `uagents_core.contrib.protocols.chat` | uagents is too old to include the chat protocol | `pip install -U uagents` |
| `TypeError` about an unexpected keyword (`loop`, `mailbox`) in `Agent(...)` | Different constructor in this version | Compare with the printed signature and adjust the `Agent(...)` call in `StandaloneCaller._run`. |
| `caller agent is not running` or an address-in-use message | Port 8791 or 8792 (self-test) or 8765 (caller) is taken | Free the port, or change it (`--port`, `AGENT_CALL_PORT`, or the numbers in the self-test). |
| `send failed` in the first check | This version did not deliver between two agents in one process | Run the two agents under a `Bureau` instead for the test, or skip to the live smoke test and rely on that. |
| `AttributeError` on `run_async` | Older uagents | Upgrade; the adapter needs `Agent.run_async`. |
| Protocol verification error on `include` | Spec in this version lists more message types | Add an empty handler for each type the error names. |

After any change to `agent_call.py`, rerun `python selftest_local.py` until it prints `SELFTEST PASS`.
