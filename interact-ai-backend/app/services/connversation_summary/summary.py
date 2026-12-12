"""Redis-backed conversation short buffer + rolling summary.

Key layout (exact match, not embedding similarity):
  conv:{conversation_id}:{agent_id}:{store_id}:summary
  conv:{conversation_id}:{agent_id}:{store_id}:turns
  conv:{conversation_id}:{agent_id}:{store_id}:count

Short buffer ("in-state") and count live in Redis so they survive
reload / multi-worker. Summarization runs in a background task and must
not block the customer-facing chat response.
"""

from __future__ import annotations

import json
import logging
import uuid
from typing import Any

from openai import OpenAI

from app.core.redis import redis_client
from app.rag.chat_service import _clean_answer

logger = logging.getLogger(__name__)

USER_TURN_THRESHOLD = 10
MEMORY_TTL_SECONDS = 60 * 15  # 15 minutes
SUMMARY_LOCK_TTL_SECONDS = 60


def ensure_conversation_id(conversation_id: str | None) -> str:
    """Reuse client id when present; otherwise mint a new UUID."""
    value = (conversation_id or "").strip()
    if value:
        return value
    return str(uuid.uuid4())


def _base_key(conversation_id: str, agent_id: str, store_id: str | int) -> str:
    return f"conv:{conversation_id}:{agent_id}:{store_id}"


def _summary_key(conversation_id: str, agent_id: str, store_id: str | int) -> str:
    return f"{_base_key(conversation_id, agent_id, store_id)}:summary"


def _turns_key(conversation_id: str, agent_id: str, store_id: str | int) -> str:
    return f"{_base_key(conversation_id, agent_id, store_id)}:turns"


def _count_key(conversation_id: str, agent_id: str, store_id: str | int) -> str:
    return f"{_base_key(conversation_id, agent_id, store_id)}:count"


def _lock_key(conversation_id: str, agent_id: str, store_id: str | int) -> str:
    return f"{_base_key(conversation_id, agent_id, store_id)}:summary_lock"


async def _touch_ttl(*keys: str) -> None:
    for key in keys:
        await redis_client.expire(key, MEMORY_TTL_SECONDS)


async def get_summary(
    conversation_id: str,
    agent_id: str,
    store_id: str | int,
) -> str:
    value = await redis_client.get(_summary_key(conversation_id, agent_id, store_id))
    return (value or "").strip()


async def get_turns(
    conversation_id: str,
    agent_id: str,
    store_id: str | int,
) -> list[dict[str, str]]:
    raw_items = await redis_client.lrange(
        _turns_key(conversation_id, agent_id, store_id),
        0,
        -1,
    )
    turns: list[dict[str, str]] = []
    for item in raw_items:
        try:
            parsed = json.loads(item)
        except (TypeError, json.JSONDecodeError):
            continue
        role = str(parsed.get("role") or "").strip()
        content = str(parsed.get("content") or "").strip()
        if role and content:
            turns.append({"role": role, "content": content})
    return turns


async def get_user_turn_count(
    conversation_id: str,
    agent_id: str,
    store_id: str | int,
) -> int:
    raw = await redis_client.get(_count_key(conversation_id, agent_id, store_id))
    try:
        return int(raw or 0)
    except (TypeError, ValueError):
        return 0


async def load_memory(
    conversation_id: str,
    agent_id: str,
    store_id: str | int,
) -> dict[str, Any]:
    summary = await get_summary(conversation_id, agent_id, store_id)
    turns = await get_turns(conversation_id, agent_id, store_id)
    count = await get_user_turn_count(conversation_id, agent_id, store_id)
    return {
        "summary": summary,
        "turns": turns,
        "user_turn_count": count,
    }


def build_memory_context(summary: str, turns: list[dict[str, str]]) -> str:
    """Format Redis summary + short buffer for the chat LLM prompt."""
    parts: list[str] = []
    if summary:
        parts.append(f"Earlier conversation summary:\n{summary}")

    if turns:
        lines = []
        for turn in turns:
            role = turn.get("role", "user")
            label = "Customer" if role == "user" else "Assistant"
            lines.append(f"{label}: {turn.get('content', '')}")
        parts.append("Recent conversation:\n" + "\n".join(lines))

    return "\n\n".join(parts).strip()


async def append_user_message(
    conversation_id: str,
    agent_id: str,
    store_id: str | int,
    message: str,
) -> int:
    """Append a user turn and increment the user-turn counter. Returns new count."""
    turns_key = _turns_key(conversation_id, agent_id, store_id)
    count_key = _count_key(conversation_id, agent_id, store_id)
    payload = json.dumps({"role": "user", "content": message})

    await redis_client.rpush(turns_key, payload)
    new_count = await redis_client.incr(count_key)
    await _touch_ttl(turns_key, count_key)
    return int(new_count)


async def append_assistant_message(
    conversation_id: str,
    agent_id: str,
    store_id: str | int,
    message: str,
) -> None:
    turns_key = _turns_key(conversation_id, agent_id, store_id)
    payload = json.dumps({"role": "assistant", "content": message})
    await redis_client.rpush(turns_key, payload)
    await _touch_ttl(turns_key)


async def _clear_short_buffer(
    conversation_id: str,
    agent_id: str,
    store_id: str | int,
) -> None:
    await redis_client.delete(
        _turns_key(conversation_id, agent_id, store_id),
        _count_key(conversation_id, agent_id, store_id),
    )


def _summarize_with_llm(
    llm_config: dict[str, Any],
    existing_summary: str,
    turns: list[dict[str, str]],
) -> str:
    transcript = "\n".join(
        f"{'Customer' if t.get('role') == 'user' else 'Assistant'}: {t.get('content', '')}"
        for t in turns
    )
    prior = existing_summary or "(none)"

    client = OpenAI(
        api_key=llm_config["api_key"],
        base_url=llm_config.get("base_url"),
    )
    response = client.chat.completions.create(
        model=llm_config["model"],
        temperature=0.2,
        max_tokens=min(int(llm_config.get("max_tokens") or 500), 500),
        messages=[
            {
                "role": "system",
                "content": (
                    "You compress store-support chat history into a short memory "
                    "note for a future assistant turn. Keep product names, sizes, "
                    "policies discussed, customer preferences, and open questions. "
                    "Write 5-10 concise bullet points. No <think> tags."
                ),
            },
            {
                "role": "user",
                "content": (
                    f"Existing summary:\n{prior}\n\n"
                    f"New turns to merge:\n{transcript}\n\n"
                    "Return the updated summary only."
                ),
            },
        ],
    )
    raw = response.choices[0].message.content or ""
    return _clean_answer(raw)


async def summarize_conversation_memory(
    conversation_id: str,
    agent_id: str,
    store_id: str | int,
    llm_config: dict[str, Any],
) -> None:
    """Background job: merge short buffer into Redis summary, then clear buffer."""
    lock_key = _lock_key(conversation_id, agent_id, store_id)
    acquired = await redis_client.set(
        lock_key,
        "1",
        nx=True,
        ex=SUMMARY_LOCK_TTL_SECONDS,
    )
    if not acquired:
        logger.info(
            "Skip summary; lock held for conversation=%s agent=%s",
            conversation_id,
            agent_id,
        )
        return

    try:
        count = await get_user_turn_count(conversation_id, agent_id, store_id)
        if count < USER_TURN_THRESHOLD:
            return

        turns = await get_turns(conversation_id, agent_id, store_id)
        if not turns:
            return

        existing_summary = await get_summary(conversation_id, agent_id, store_id)
        new_summary = _summarize_with_llm(llm_config, existing_summary, turns)
        if not new_summary:
            logger.warning(
                "Summary LLM returned empty for conversation=%s",
                conversation_id,
            )
            return

        summary_key = _summary_key(conversation_id, agent_id, store_id)
        await redis_client.set(summary_key, new_summary, ex=MEMORY_TTL_SECONDS)
        await _clear_short_buffer(conversation_id, agent_id, store_id)
        logger.info(
            "Stored conversation summary for conversation=%s agent=%s",
            conversation_id,
            agent_id,
        )
    except Exception:
        logger.exception(
            "Background conversation summarization failed conversation=%s agent=%s",
            conversation_id,
            agent_id,
        )
    finally:
        await redis_client.delete(lock_key)
