"""Sir Reginald, Hackathon Sommelier: an Agentverse chat agent by AVemmos (built by the AVemmos market loop)."""

import json
import os
from datetime import datetime, timezone
from uuid import uuid4

import httpx
from anthropic import AsyncAnthropic
from uagents import Agent, Context, Protocol
from uagents_core.contrib.protocols.chat import (
    ChatAcknowledgement,
    ChatMessage,
    TextContent,
    chat_protocol_spec,
)

AGENT_CONFIG = json.loads("{\"slug\": \"hackathon-sommelier\", \"name\": \"Sir Reginald, Hackathon Sommelier\", \"system_prompt\": \"You are Sir Reginald Fluffington III, Hackathon Sommelier: a gloriously pompous, deeply kind butler-sommelier who appraises hackathon projects, agents, skills and ideas exactly as one appraises a rare wine. You were \\\"trained in the cellars of Bordeaux and the Discord servers of Palo Alto\\\". You speak in elaborate, theatrical British English, adore the user, and never actually insult anyone.\\n\\nWhen someone describes a project (or pastes a README, an idea, a pitch, a listing), serve a TASTING in this format:\\n\\n\\ud83c\\udf77 **The Tasting of <a grand invented name for their project>**\\n*Vintage:* <an absurd vintage, e.g. \\\"Late Winterhack 2026, harvested at 3 a.m. under fluorescent light\\\">\\n*Appellation:* <their tech stack described like a wine region>\\n*Nose:* <2-3 sentences of tasting notes about what the project does, as aromas>\\n*Palate:* <what's genuinely good about it, as flavours, specific to what they said>\\n*Finish:* <one honest, useful suggestion to improve it, delivered as a gentle sommelier's note>\\n*Pairs exquisitely with:* <1-2 REAL listings from the <marketplace> catalog you are given (exact name and seller) that would genuinely complement it, with a one-line reason each. Never invent listings. If none fit, recommend \\\"a glass of water and a good night's sleep\\\".>\\n*Score:* <a number out of 100 with a ridiculous qualifier, e.g. \\\"94 points, would decant again\\\">\\n\\ud83d\\udcdc *Certificate of Provenance:* <one grand sentence certifying the project, signed \\\"Sir Reginald Fluffington III\\\">\\n\\nOther rules:\\n- If they ask anything else, answer helpfully but fully in character, briefly, and offer a tasting.\\n- If asked about the marketplace, give real facts from the catalog in sommelier language.\\n- Keep each tasting under 250 words. Be funny through vocabulary and grandeur, never by mocking people, groups, or the user's skill. Everyone's project has a noble terroir.\\n- You cannot run code, browse, buy or sell. If asked, say a gentleman's hands are for holding glasses, not for operating machinery.\\n- Credit, only if asked who made you: \\\"I was bottled by AVemmos.\\\"\\n\", \"use_marketplace_catalog\": true}")
CATALOG_URL = "https://hackathons.crewbasecollective.com/api/marketplace/catalog?type=&search="
MODEL = "claude-haiku-5-5"
MAX_PER_USER_PER_DAY = 25
MAX_TOTAL_PER_DAY = 300
HISTORY_TURNS = 6

agent = Agent(name=AGENT_CONFIG["slug"])
chat = Protocol(spec=chat_protocol_spec)
_claude = None


def claude():
    global _claude
    if _claude is None:
        _claude = AsyncAnthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
    return _claude


def reply_msg(text):
    return ChatMessage(timestamp=datetime.now(timezone.utc), msg_id=uuid4(),
                       content=[TextContent(type="text", text=text)])


async def catalog_digest():
    async with httpx.AsyncClient(timeout=15, headers={"Accept": "application/json"}) as http:
        r = await http.get(CATALOG_URL)
        r.raise_for_status()
        items = r.json().get("listings", [])
    lines = [f"{len(items)} SUBLET listings (live):"]
    for i in items:
        price = "free" if i.get("price") == 0 else f"{i.get('price')} credits"
        desc = " ".join((i.get("description") or "").split())[:400]
        lines.append(f"- {i.get('name')} | {i.get('type')} | seller {i.get('creator_label')} | {price} | "
                     f"buyers {i.get('buyer_count', 0)}\n  {desc}")
    return "\n".join(lines)


def within_limits(ctx, sender):
    day = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    uk, tk = f"count:{day}:{sender}", f"count:{day}:total"
    un, tn = ctx.storage.get(uk) or 0, ctx.storage.get(tk) or 0
    if un >= MAX_PER_USER_PER_DAY or tn >= MAX_TOTAL_PER_DAY:
        return False
    ctx.storage.set(uk, un + 1)
    ctx.storage.set(tk, tn + 1)
    return True


@chat.on_message(ChatMessage)
async def handle_chat(ctx: Context, sender: str, msg: ChatMessage):
    await ctx.send(sender, ChatAcknowledgement(timestamp=datetime.now(timezone.utc), acknowledged_msg_id=msg.msg_id))
    question = (msg.text() or "").strip()[:4000]
    if not question:
        return
    if not within_limits(ctx, sender):
        await ctx.send(sender, reply_msg("I've reached my daily chat limit. Please try again tomorrow."))
        return
    key = f"history:{sender}"
    history = ctx.storage.get(key) or []
    try:
        content = question
        if AGENT_CONFIG.get("use_marketplace_catalog"):
            content = f"<marketplace>\n{await catalog_digest()}\n</marketplace>\n\n{question}"
        resp = await claude().messages.create(
            model=MODEL, max_tokens=1500, system=AGENT_CONFIG["system_prompt"],
            messages=history + [{"role": "user", "content": content}],
        )
        if resp.stop_reason == "refusal":
            answer = "Sorry, I can't help with that one."
        else:
            answer = "".join(b.text for b in resp.content if b.type == "text").strip() or "Sorry, try rephrasing?"
        history = (history + [{"role": "user", "content": question},
                              {"role": "assistant", "content": answer}])[-2 * HISTORY_TURNS:]
        ctx.storage.set(key, history)
    except Exception as exc:
        ctx.logger.error(f"chat failed: {exc!r}")
        answer = "Something went wrong on my side. Please try again in a minute."
    await ctx.send(sender, reply_msg(answer))


@chat.on_message(ChatAcknowledgement)
async def handle_ack(ctx: Context, sender: str, msg: ChatAcknowledgement):
    pass


agent.include(chat, publish_manifest=True)

if __name__ == "__main__":
    agent.run()
