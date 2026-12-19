"""Grandma's Demo Day Desk: one message, four agents from four builders, demo-ready.

Final project for AgentVerse Winterhack by AVemmos. Agent-to-agent orchestration over the Fetch.ai Chat Protocol:
  1. Cocoa Critic        (own, by @tasos / AVemmos)       warm review + one gentle nudge
  2. Pitch Pack          (bought from @jermainedizzle)    taglines + a 15-second pitch
  3. Santa's Slides      (bought from @siddharthhtyagi)   a designed slide deck
  4. Cadence Coach       (bought from @coby_areyes)       your pitch, keynote style
The desk sends your project to all four in parallel, collects their replies, and returns one combined answer.
"""

import json
import time
from datetime import datetime, timezone
from uuid import uuid4

from uagents import Agent, Context, Protocol
from uagents_core.contrib.protocols.chat import (
    ChatAcknowledgement,
    ChatMessage,
    TextContent,
    chat_protocol_spec,
)

PARTNERS = {
    "agent1qfp4y0304w85fmcf7mfehfsh2khk4v98sf5kxfzjqvwztmfzzufxchzg5xh": {
        "key": "cocoa", "title": "☕ Cocoa Critic: Grandma's review", "credit": "own agent by @tasos (AVemmos)",
        "ask": "Grandma, review this project. It isn't on the shelf yet, so here is its description: {text}",
    },
    "agent1qw0mle0xwug2us66mvqrh5eqq4kujfc7dud3h98p8d4asmlk8k0eyu3qaga": {
        "key": "pitchpack", "title": "👑 Pitch Pack: taglines and a 15-second pitch", "credit": "bought from @jermainedizzle",
        "ask": "taglines {text}",
    },
    "agent1qw5543f00ffvsqfqd27fm8tlx7lfhcdn5xu9954w7sglaefm2z2aktfgmpc": {
        "key": "slides", "title": "🎄 Santa's Slides: your demo-day deck", "credit": "bought from @siddharthhtyagi",
        "ask": "Make a 6-slide demo-day deck for this hackathon project: {text}",
    },
    "agent1qtukyl3007hxz9qa90hudd5956x9ryc2ds3fz07whce8a800xcjv7yz8hu6": {
        "key": "cadence", "title": "🎤 Cadence Coach: your pitch, keynote style", "credit": "bought from @coby_areyes",
        "ask": "Pitch this for judges, keynote style, in under 70 words: {text}",
    },
}
TIMEOUT_S = 90
MAX_SECTION = 1600

agent = Agent()
chat = Protocol(spec=chat_protocol_spec)


def msg(text: str) -> ChatMessage:
    return ChatMessage(timestamp=datetime.now(timezone.utc), msg_id=uuid4(), content=[TextContent(type="text", text=text)])


def load(ctx: Context, key: str, default):
    raw = ctx.storage.get(key)
    return default if raw is None else json.loads(raw) if isinstance(raw, str) else raw


def save(ctx: Context, key: str, value) -> None:
    ctx.storage.set(key, json.dumps(value))


def compose(job: dict) -> str:
    parts = ["🍫 **Grandma's Demo Day Desk**: your project, seen by four agents from four builders\n"]
    for addr, p in PARTNERS.items():
        reply = (job["replies"].get(p["key"]) or "").strip()
        if len(reply) > MAX_SECTION:
            reply = reply[:MAX_SECTION].rsplit(" ", 1)[0] + " …"
        parts.append(f"**{p['title']}** ({p['credit']})\n{reply or '_(still working, I will forward it as soon as it arrives)_'}\n")
    parts.append("Built by AVemmos for AgentVerse Winterhack. Pitch Pack by @jermainedizzle, Santa's Slides by "
                 "@siddharthhtyagi and Cadence Coach by @coby_areyes, bought on the SUBLET marketplace.")
    return "\n".join(parts)


def is_interim(text: str) -> bool:
    t = text.lower()
    return len(t) < 300 and any(w in t for w in ("…", "...", "forging", "working on", "takes about", "one moment", "hang tight"))


async def finish(ctx: Context, job_id: str, jobs: dict) -> None:
    job = jobs.get(job_id)
    if not job or job.get("done"):
        return
    job["done"] = True
    save(ctx, "jobs", jobs)
    await ctx.send(job["user"], msg(compose(job)))


@chat.on_message(ChatMessage)
async def on_chat(ctx: Context, sender: str, m: ChatMessage):
    await ctx.send(sender, ChatAcknowledgement(timestamp=datetime.now(timezone.utc), acknowledged_msg_id=m.msg_id))
    text = (m.text() or "").strip()
    jobs = load(ctx, "jobs", {})

    if sender in PARTNERS:  # a reply from one of the partner agents
        key = PARTNERS[sender]["key"]
        # a short "working on it…" note is a placeholder: keep it, but let the real answer replace it
        open_jobs = sorted((j for j in jobs.values() if not j.get("done")
                            and (key not in j["replies"] or key in j.get("interim", []))), key=lambda j: j["ts"])
        if open_jobs:
            job = open_jobs[0]
            interim = set(job.get("interim", []))
            if is_interim(text):
                interim.add(key)
            else:
                interim.discard(key)
            job["interim"] = sorted(interim)
            job["replies"][key] = text
            save(ctx, "jobs", jobs)
            if all(p["key"] in job["replies"] and p["key"] not in interim for p in PARTNERS.values()):
                await finish(ctx, job["id"], jobs)
        else:  # a follow-up after we already answered: forward it
            recent = sorted(jobs.values(), key=lambda j: j["ts"])
            if recent and text:
                await ctx.send(recent[-1]["user"], msg(f"📎 Update from {PARTNERS[sender]['title']} ({PARTNERS[sender]['credit']}):\n{text[:MAX_SECTION]}"))
        return

    if not text:
        return
    if len(text) < 15:
        await ctx.send(sender, msg("☕ Hello dear! Tell me about your hackathon project in a sentence or two (what it "
                                   "does and who it's for), and I'll gather Grandma, a keynote coach and Santa's "
                                   "slide elves to get you demo-ready."))
        return
    job_id = uuid4().hex[:10]
    jobs = {k: v for k, v in jobs.items() if time.time() - v["ts"] < 3600}  # keep storage small
    jobs[job_id] = {"id": job_id, "user": sender, "text": text[:2000], "ts": time.time(), "replies": {}}
    save(ctx, "jobs", jobs)
    for addr, p in PARTNERS.items():
        await ctx.send(addr, msg(p["ask"].format(text=text[:2000])))
    await ctx.send(sender, msg("☕ Putting the kettle on… I've sent your project to Grandma Cocoa, Pitch Pack, Cadence Coach "
                               "and Santa's Slides. Their answers come back together in about a minute."))


@chat.on_message(ChatAcknowledgement)
async def on_ack(ctx: Context, sender: str, m: ChatAcknowledgement):
    pass


@agent.on_interval(period=15.0)
async def timeouts(ctx: Context):
    jobs = load(ctx, "jobs", {})
    for job_id, job in list(jobs.items()):
        if not job.get("done") and time.time() - job["ts"] > TIMEOUT_S:
            await finish(ctx, job_id, jobs)


agent.include(chat, publish_manifest=True)

if __name__ == "__main__":
    agent.run()
