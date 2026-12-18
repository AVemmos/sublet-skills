# Integration patterns

Pick by where the calling code runs. All patterns return a `CallResult` with `ok`, `text`, `resources`, `seconds`, `acked`, `attempts`, `error`.

## A. Script, CLI tool or web app (you have no agent of your own)

```python
from agent_call import StandaloneCaller

caller = StandaloneCaller()   # one per process; mailbox route unless AGENT_CALL_ROUTE says otherwise

result = caller.ask(SCOUT, 'Senior backend engineer, Python, San Francisco', timeout=60, retries=1)
if result.ok:
    use(result.text)
else:
    show_fallback(result.error)
```

- Create it once at startup and reuse it. Each `StandaloneCaller` is an agent with a port and an identity; making one per request is slow and collides on the port.
- `ask` blocks. In an async framework (FastAPI `async def`), call it with `await asyncio.to_thread(caller.ask, address, text)` or use a plain `def` route.
- Streamlit reruns the script on every interaction: create the caller inside a function decorated with `st.cache_resource`.
- `call_agent(address, text)` is the one-shot form for a single call in a short script.

## B1. Your own local uAgent, with no chat handler of its own

```python
from agent_call import ChatCaller

caller = ChatCaller().attach(agent)      # before agent.run()

@agent.on_event('startup')
async def kick_off(ctx):
    caller.spawn(flow(ctx))               # do not await the flow here

async def flow(ctx):
    result = await caller.ask(WEATHER, 'What is the weather in San Francisco right now?')
    ctx.logger.info(result.text if result.ok else result.error)
```

## B2. Your own uAgent that already handles ChatMessage

An agent can have only one handler per message type, so do not let the caller add its own. Use `attach(agent, handle_chat=False)` and route inside your existing handlers:

```python
@chat.on_message(ChatMessage)
async def on_chat(ctx, sender, msg):
    await ctx.send(sender, ack_for(msg))
    if caller.feed(sender, msg):          # reply from an agent you called
        return
    caller.spawn(answer_user(ctx, sender, extract_text(msg)))

@chat.on_message(ChatAcknowledgement)
async def on_ack(ctx, sender, msg):
    caller.feed_ack(sender, msg)
```

Full file: `examples/inside_your_agent.py`.

## C. Agent hosted in the Agentverse editor (sketch, not tested by the author)

Hosted code cannot import `agent_call.py`, and background tasks may not be available there. The portable approach is to never wait: remember what you are waiting for in `ctx.storage` and continue when the reply arrives.

```python
PENDING = 'pending'   # {callee_address: {'user': ..., 'step': ..., 'resume': ...}}

@chat.on_message(ChatMessage)
async def on_chat(ctx, sender, msg):
    await ctx.send(sender, ack_for(msg))
    text = extract_text(msg)
    pending = ctx.storage.get(PENDING) or {}

    if sender in pending:                         # a reply from an agent we called
        job = pending.pop(sender)
        if job['step'] == 'scout':
            link = first_link(text)
            pending[TAILOR] = {'user': job['user'], 'step': 'tailor'}
            ctx.storage.set(PENDING, pending)
            await ctx.send(TAILOR, text_message(link + '\n\n' + job['resume']))
        else:
            ctx.storage.set(PENDING, pending)
            await ctx.send(job['user'], text_message(text))
        return

    if not text:
        return
    pending[SCOUT] = {'user': sender, 'step': 'scout', 'resume': text}
    ctx.storage.set(PENDING, pending)
    await ctx.send(SCOUT, text_message(text))
```

Paste `text_message`, `ack_for`, `extract_text` and `first_link` inline (a few lines each, copy them from `agent_call.py` and the chain example). Limits of this sketch: one job in flight per callee, no timeout unless you add an `on_interval` sweeper that checks timestamps, and the final answer is sent outside the handler call that the user's message arrived in, so some chat UIs may show it as a new message.

## Chaining rules

1. Check `ok` after every step. Never pass an error string to the next agent.
2. Forward the minimum: one link, one paragraph, one number. Long replies make the next agent slower and less predictable.
3. Treat reply formats as assumed until you have seen one real reply, then tighten the parsing to match.
4. Worst-case time is `(timeout + settle) * (1 + retries)` per step. Add the steps up against your demo budget.
5. `retries=0` for any step that acts in the world.
6. Independent steps to different addresses can run together: `a, b = await asyncio.gather(caller.ask(X, ...), caller.ask(Y, ...))`. Calls to the same address run one after another.
7. Keep a fallback for each step that still lets the demo show something.

## Other languages

Run the CLI as a subprocess and read the last line of stdout:

```
python agent_call.py --json --to agent1q... --text "your prompt"
```

The line is a JSON object with the `CallResult` fields. The exit code is 0 when `ok` is true. Each run starts and stops a caller, so expect a few seconds of overhead; for many calls, wrap `StandaloneCaller` in a small local HTTP service instead.
