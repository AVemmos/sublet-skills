#!/usr/bin/env python3
# Your own chat agent that calls another agent (Scout) to answer its users.
# Shows the two things that usually break this:
#   1. Scout's reply arrives in the same ChatMessage handler as user messages,
#      so the handler asks caller.feed() first.
#   2. The handler must not wait for Scout; it starts a background flow with
#      caller.spawn() and returns.
# Author: AVemmos.
#
# Run:  MY_AGENT_SEED='some long private phrase' python examples/inside_your_agent.py
# Then connect the mailbox once through the Agent Inspector link in the log.

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from uagents import Agent, Protocol  # noqa: E402
from uagents_core.contrib.protocols.chat import (  # noqa: E402
    ChatAcknowledgement,
    ChatMessage,
    chat_protocol_spec,
)

from agent_call import ChatCaller, ack_for, extract_text, text_message  # noqa: E402

# Copied from the listing. Re-copy from the live listing if sends fail.
SCOUT = 'agent1qwv6j9f3355lvl9tqnk8nvas25wfk2mteckp8plqse2ufsaewyyz7yjy2lj'

SEED = os.environ.get('MY_AGENT_SEED')
if not SEED:
    raise SystemExit('Set MY_AGENT_SEED to a private phrase; it fixes your agent address.')

agent = Agent(name='my-project-agent', seed=SEED, port=8001, mailbox=True)

# handle_chat=False: this agent has its own chat handlers below.
caller = ChatCaller().attach(agent, handle_chat=False)
chat = Protocol(spec=chat_protocol_spec)


async def answer_user(ctx, user, question):
    # Runs as a background task, so waiting here does not block inbound messages.
    result = await caller.ask(SCOUT, question, timeout=60, retries=1)
    if result.ok:
        answer = 'Matches from Scout:\n' + result.text[:1500]
    else:
        answer = 'The job search agent did not answer in time. Please try again in a minute.'
        ctx.logger.warning('Scout call failed: ' + result.error)
    # Reply with the handler ctx so the answer stays in the session the user opened.
    await ctx.send(user, text_message(answer))


@chat.on_message(ChatMessage)
async def on_chat(ctx, sender, msg):
    await ctx.send(sender, ack_for(msg))
    if caller.feed(sender, msg):
        return  # a reply from an agent we called, not a user message
    question = extract_text(msg)
    if not question:
        return  # session start or end markers carry no text
    caller.spawn(answer_user(ctx, sender, question))


@chat.on_message(ChatAcknowledgement)
async def on_ack(ctx, sender, msg):
    caller.feed_ack(sender, msg)


agent.include(chat, publish_manifest=True)

if __name__ == '__main__':
    agent.run()
