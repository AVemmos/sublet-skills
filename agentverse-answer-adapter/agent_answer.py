#!/usr/bin/env python3
# agent_answer.py: make a plain Python function answer as a Fetch.ai chat agent. Author: AVemmos.
# Reply logic is standard library; serving needs Python 3.10+ and: pip install uagents
#   python agent_answer.py --selftest   offline, no uagents needed (expect 9/9)
#   python agent_answer.py --loopback   one real ChatMessage round trip in one process
#   python agent_answer.py --fn mymodule:answer --name my-agent   (seed from $AGENT_SEED)
import argparse, asyncio, collections, contextlib, importlib, inspect, io, json, os, sys, threading, time, traceback
from datetime import datetime, timezone
from uuid import uuid4


class Responder:
    # Wraps fn(text) or fn(text, sender), sync or async, and returns safe reply text.
    def __init__(self, fn, timeout=25.0, max_chars=3500, help_text='Send me a text message.'):
        self.fn, self.timeout, self.max_chars, self.help_text = fn, timeout, max_chars, help_text
        self.two = len(inspect.signature(fn).parameters) >= 2
        self.seen = collections.OrderedDict()  # msg_id -> reply, or None while running

    async def reply(self, sender, msg_id, text):
        # Returns reply text, or None for a duplicate msg_id that is still being answered.
        if msg_id in self.seen:
            return self.seen[msg_id]
        text = (text or '').strip()
        if not text:
            return self.help_text
        self.seen[msg_id] = None
        while len(self.seen) > 500:
            self.seen.popitem(last=False)
        args = (text, sender) if self.two else (text,)
        try:
            job = self.fn(*args) if inspect.iscoroutinefunction(self.fn) else asyncio.to_thread(self.fn, *args)
            out = await asyncio.wait_for(job, self.timeout)
            if not isinstance(out, str):
                out = json.dumps(out, default=str, ensure_ascii=False)
            out = out.strip() or 'No answer for that input.'
        except asyncio.TimeoutError:
            out = 'No answer within %g s, so I stopped. Try a smaller request.' % self.timeout
        except Exception as exc:
            traceback.print_exc(file=sys.stderr)  # full error stays in your terminal, never in the reply
            out = 'Sorry, that request failed on my side (%s). Try again or rephrase.' % type(exc).__name__
        if len(out) > self.max_chars:
            out = out[:self.max_chars] + '\n[cut at %d characters]' % self.max_chars
        self.seen[msg_id] = out
        return out


def _chat():
    from uagents_core.contrib.protocols import chat
    return chat


def _now():
    return datetime.now(timezone.utc)


def _text(c, msg):
    return ''.join(x.text for x in msg.content if isinstance(x, c.TextContent))


def build_agent(resp, name, seed, port=None, mailbox=False, publish=True):
    from uagents import Agent, Protocol
    c = _chat()
    kw = {'name': name, 'seed': seed}
    if port:
        kw['port'] = port
    if mailbox:
        kw['mailbox'] = True
    agent = Agent(**kw)
    proto = Protocol(spec=c.chat_protocol_spec)

    @proto.on_message(c.ChatMessage)
    async def on_chat(ctx, sender, msg):
        await ctx.send(sender, c.ChatAcknowledgement(timestamp=_now(), acknowledged_msg_id=msg.msg_id))
        out = await resp.reply(sender, str(msg.msg_id), _text(c, msg))
        if out is not None:
            await ctx.send(sender, c.ChatMessage(timestamp=_now(), msg_id=uuid4(), content=[
                c.TextContent(type='text', text=out), c.EndSessionContent(type='end-session')]))

    @proto.on_message(c.ChatAcknowledgement)
    async def on_ack(ctx, sender, msg):
        pass

    agent.include(proto, publish_manifest=publish)
    return agent


def loopback():
    from uagents import Agent, Bureau, Protocol
    c = _chat()
    server = build_agent(Responder(lambda t: 'echo: ' + t), 'answer-loopback', 'answer adapter loopback server, test only', publish=False)
    client = Agent(name='loopback-client', seed='answer adapter loopback client, test only')
    proto = Protocol(spec=c.chat_protocol_spec)

    @client.on_event('startup')
    async def go(ctx):
        await ctx.send(server.address, c.ChatMessage(timestamp=_now(), msg_id=uuid4(), content=[c.TextContent(type='text', text='ping')]))

    @proto.on_message(c.ChatMessage)
    async def back(ctx, sender, msg):
        ok = _text(c, msg) == 'echo: ping'
        print(('LOOPBACK PASS ' if ok else 'LOOPBACK FAIL ') + repr(_text(c, msg)), flush=True)
        os._exit(0 if ok else 1)

    @proto.on_message(c.ChatAcknowledgement)
    async def ack(ctx, sender, msg):
        pass

    client.include(proto)
    threading.Timer(25, lambda: (print('LOOPBACK FAIL no reply in 25 s', flush=True), os._exit(1))).start()
    bureau = Bureau()
    bureau.add(server)
    bureau.add(client)
    bureau.run()


def selftest():
    calls = []

    def echo(t):
        calls.append(t)
        return 'echo: ' + t

    async def aecho(t):
        return 'async: ' + t

    def boom(t):
        raise ValueError('secret detail')

    def slow(t):
        time.sleep(0.3)
        return 'late'

    async def run():
        r = Responder(echo)
        first, again = await r.reply('s', 'm1', 'hi'), await r.reply('s', 'm1', 'hi')
        with contextlib.redirect_stderr(io.StringIO()):
            err = await Responder(boom).reply('s', 'm', 'x')
        cut = await Responder(lambda t: 'z' * 50, max_chars=10).reply('s', 'm', 'x')
        return [
            ('sync function', first == 'echo: hi'),
            ('duplicate message id not re-run', again == first and calls == ['hi']),
            ('async function', await Responder(aecho).reply('s', 'm', 'hi') == 'async: hi'),
            ('fn(text, sender)', await Responder(lambda t, s: s + '|' + t).reply('agent1qx', 'm', 'hi') == 'agent1qx|hi'),
            ('empty text gets help', await Responder(echo, help_text='HELP').reply('s', 'm', '  ') == 'HELP'),
            ('error hidden from caller', 'failed' in err and 'secret' not in err and 'Traceback' not in err),
            ('timeout', 'stopped' in await Responder(slow, timeout=0.05).reply('s', 'm', 'x')),
            ('long reply cut', cut.startswith('z' * 10 + '\n[cut')),
            ('non-string becomes JSON', await Responder(lambda t: {'n': 1}).reply('s', 'm', 'x') == '{"n": 1}'),
        ]

    results = asyncio.run(run())
    for name, ok in results:
        print(('PASS  ' if ok else 'FAIL  ') + name)
    good = sum(1 for _, ok in results if ok)
    print('%d/%d' % (good, len(results)))
    return 0 if good == len(results) else 1


def main():
    p = argparse.ArgumentParser(description='Serve fn(text) as a Fetch.ai chat agent.')
    p.add_argument('--fn', help='module:function, e.g. mymodule:answer')
    p.add_argument('--name', default='my-answer-agent')
    p.add_argument('--seed-env', default='AGENT_SEED', help='env var holding your secret seed phrase')
    p.add_argument('--port', type=int, default=8001)
    p.add_argument('--timeout', type=float, default=25.0)
    p.add_argument('--max-chars', type=int, default=3500)
    p.add_argument('--help-text', default='Send me a text message.')
    p.add_argument('--no-mailbox', action='store_true', help='local only, no Agentverse mailbox')
    p.add_argument('--selftest', action='store_true')
    p.add_argument('--loopback', action='store_true')
    a = p.parse_args()
    if a.selftest:
        sys.exit(selftest())
    if a.loopback:
        return loopback()
    if not a.fn or ':' not in a.fn:
        p.error('--fn module:function is required')
    seed = os.environ.get(a.seed_env)
    if not seed:
        sys.exit('Set %s to a long private phrase first. It fixes your agent address; keep it out of code.' % a.seed_env)
    sys.path.insert(0, os.getcwd())
    mod, _, name = a.fn.partition(':')
    fn = getattr(importlib.import_module(mod), name)
    agent = build_agent(Responder(fn, a.timeout, a.max_chars, a.help_text), a.name, seed, a.port, not a.no_mailbox)
    print('Agent address: %s' % agent.address, flush=True)
    print('Profile, once the mailbox is connected: https://agentverse.ai/agents/details/%s/profile' % agent.address, flush=True)
    agent.run()


if __name__ == '__main__':
    main()
