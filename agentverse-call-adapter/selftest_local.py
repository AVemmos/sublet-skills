#!/usr/bin/env python3
# Offline loopback test for agent_call.py. No network, no account, no keys.
# Starts an echo agent and a caller in one process and checks: reply text,
# acknowledgement tracking, timeout plus one retry, and recovery after a timeout.
# Author: AVemmos.
#
# Run: python selftest_local.py        (uses local ports 8791 and 8792)

import sys

from agent_call import (
    Agent,
    ChatAcknowledgement,
    ChatMessage,
    Protocol,
    StandaloneCaller,
    ack_for,
    chat_protocol_spec,
    extract_text,
    text_message,
)

ECHO = {}
SEEN = {'silent': 0}


def make_echo(loop):
    echo = Agent(name='selftest-echo', seed='agent-call selftest echo - not a secret', port=8791, loop=loop)
    proto = Protocol(spec=chat_protocol_spec)

    @proto.on_message(ChatMessage)
    async def on_chat(ctx, sender, msg):
        await ctx.send(sender, ack_for(msg))
        text = extract_text(msg)
        if text.startswith('SILENT'):
            SEEN['silent'] += 1
            return
        await ctx.send(sender, text_message('echo: ' + text))

    @proto.on_message(ChatAcknowledgement)
    async def on_ack(ctx, sender, msg):
        return None

    echo.include(proto)
    ECHO['address'] = echo.address
    return [echo]


def main() -> int:
    failures = []

    def check(label, condition, detail=''):
        line = ('PASS  ' if condition else 'FAIL  ') + label
        if detail and not condition:
            line += '  -> ' + detail
        print(line)
        if not condition:
            failures.append(label)

    caller = StandaloneCaller(
        name='selftest-caller',
        seed='agent-call selftest caller - not a secret',
        port=8792,
        route='local',
        companions=make_echo,
    )
    try:
        caller.start()
        target = ECHO['address']

        first = caller.ask(target, 'ping', timeout=10, retries=0)
        check('reply text comes back', first.ok and first.text == 'echo: ping', repr(first))
        check('acknowledgement is tracked', first.acked, repr(first))

        silent = caller.ask(target, 'SILENT please', timeout=2, retries=1)
        check('timeout is reported, not raised', (not silent.ok) and 'no reply' in silent.error, repr(silent))
        check('one retry was sent', silent.attempts == 2 and SEEN['silent'] == 2, repr(silent) + ' seen=' + str(SEEN['silent']))
        check('ack without reply is visible', silent.acked, repr(silent))

        again = caller.ask(target, 'pong', timeout=10, retries=0)
        check('caller recovers after a timeout', again.ok and again.text == 'echo: pong', repr(again))
    except Exception as exc:
        check('self-test ran to the end', False, type(exc).__name__ + ': ' + str(exc))
    finally:
        caller.stop()

    print()
    if failures:
        print('SELFTEST FAIL (%d). See TROUBLESHOOTING.md, section Self-test.' % len(failures))
        return 1
    print('SELFTEST PASS')
    return 0


if __name__ == '__main__':
    sys.exit(main())
