"""Shared merchant/storefront chat completion flow."""

from __future__ import annotations

import logging
from typing import Any

from fastapi import BackgroundTasks, HTTPException
from sqlalchemy.orm import Session

from app.models.credentils import Credentials
from app.models.store_agents.store_agent import StoreAgent
from app.models.stores.stores import Stores
from app.models.tools import Tools
from app.rag.chat_service import playground_chat_service
from app.services.connversation_summary.summary import (
    USER_TURN_THRESHOLD,
    append_assistant_message,
    append_user_message,
    build_memory_context,
    ensure_conversation_id,
    load_memory,
    summarize_conversation_memory,
)
from app.services.shopify_tokens import get_offline_access_token

logger = logging.getLogger(__name__)

STOREFRONT_CHAT_CHANNELS = {"store-widget", "both"}


def resolve_runtime_llm_config(
    db: Session,
    stored: dict[str, Any],
) -> dict[str, Any]:
    """
    Build a runtime LLM config with api_key for generation.
    Supports platform default credentials (subject=llm) and inline keys.
    """
    if not isinstance(stored, dict) or not stored:
        raise HTTPException(
            status_code=400,
            detail="Agent has no llm_config. Recreate the agent with an LLM selected.",
        )

    mode = str(stored.get("mode") or "").strip().lower()
    api_key_source = str(stored.get("api_key_source") or "").strip().lower()
    model = str(stored.get("model") or "").strip()
    temperature = stored.get("temperature", 0.3)
    base_url = stored.get("base_url")

    if (
        mode == "default"
        or api_key_source == "credentials"
        or stored.get("credentials_subject") == "llm"
        or model == "default"
    ):
        row = db.query(Credentials).filter(Credentials.subject == "llm").first()

        if row is None or not isinstance(row.config, dict):
            raise HTTPException(
                status_code=404,
                detail=(
                    "Default LLM credentials not found. "
                    'Add a credentials row with subject="llm".'
                ),
            )
        cfg = row.config
        api_key = str(cfg.get("api_key") or "").strip()
        if not api_key:
            raise HTTPException(
                status_code=500,
                detail='Default LLM credentials are missing "api_key".',
            )
        resolved_model = model if model and model != "default" else (
            str(cfg.get("default_model") or cfg.get("model") or "").strip()
        )
        if not resolved_model:
            raise HTTPException(
                status_code=500,
                detail="Default LLM credentials are missing default_model.",
            )
        return {
            "model": resolved_model,
            "temperature": temperature,
            "api_key": api_key,
            "base_url": base_url or cfg.get("base_url"),
            "max_tokens": stored.get("max_tokens", 1000),
        }

    api_key = str(stored.get("api_key") or "").strip()
    if not api_key:
        raise HTTPException(
            status_code=400,
            detail=(
                "Custom agent is missing llm_config.api_key. "
                "Provide an API key when creating the agent, or use Default LLM."
            ),
        )
    if not model:
        raise HTTPException(
            status_code=400,
            detail="Custom agent is missing llm_config.model.",
        )

    return {
        "model": model,
        "temperature": temperature,
        "api_key": api_key,
        "base_url": base_url,
        "max_tokens": stored.get("max_tokens", 1000),
    }


def ensure_agent_is_active(agent: StoreAgent, *, audience: str) -> None:
    status = (agent.status or "").strip().lower()
    if status == "draft":
        raise HTTPException(
            status_code=409,
            detail=(
                f'Agent "{agent.name}" is in draft status. '
                f"Set status to active before using {audience}."
            ),
        )
    if status == "inactive":
        raise HTTPException(
            status_code=409,
            detail=(
                f'Agent "{agent.name}" is inactive. '
                f"Activate the agent before chatting."
            ),
        )
    if status != "active":
        raise HTTPException(
            status_code=409,
            detail=(
                f'Agent "{agent.name}" has unsupported status "{agent.status}". '
                'Expected "active".'
            ),
        )


def get_store_by_domain(db: Session, shop_domain: str) -> Stores:
    store = (
        db.query(Stores)
        .filter(Stores.shop_domain == shop_domain)
        .first()
    )
    if store is None:
        raise HTTPException(status_code=404, detail="Store not found.")

    installation_status = (store.installation_status or "").strip().lower()
    if installation_status and installation_status != "installed":
        raise HTTPException(
            status_code=403,
            detail="Store is not installed.",
        )
    return store


def get_merchant_agent(db: Session, shop: Stores, agent_id) -> StoreAgent:
    agent = (
        db.query(StoreAgent)
        .filter(
            StoreAgent.id == agent_id,
            StoreAgent.store_id == shop.id,
        )
        .first()
    )
    if agent is None:
        any_agent = (
            db.query(StoreAgent).filter(StoreAgent.id == agent_id).first()
        )
        if any_agent is None:
            raise HTTPException(
                status_code=404,
                detail=f"Agent not found for id={agent_id}.",
            )
        raise HTTPException(
            status_code=403,
            detail="Agent exists but does not belong to this shop.",
        )
    return agent


def get_storefront_chat_agent(db: Session, store: Stores) -> StoreAgent:
    agents = (
        db.query(StoreAgent)
        .filter(
            StoreAgent.store_id == store.id,
            StoreAgent.status == "active",
            StoreAgent.channel.in_(tuple(STOREFRONT_CHAT_CHANNELS)),
        )
        .order_by(StoreAgent.is_default.desc(), StoreAgent.updated_at.desc())
        .all()
    )
    if not agents:
        raise HTTPException(
            status_code=404,
            detail="No active storefront chat agent found for this shop.",
        )
    return agents[0]


def _agent_tool_ids(agent: StoreAgent) -> list[int]:
    raw = agent.tool_config
    values: list[Any] = []
    if isinstance(raw, dict):
        maybe_tools = raw.get("tools") or []
        if isinstance(maybe_tools, list):
            values = maybe_tools
    elif isinstance(raw, list):
        values = raw

    tool_ids: list[int] = []
    for value in values:
        try:
            tool_ids.append(int(value))
        except (TypeError, ValueError):
            continue
    return tool_ids


def _load_tool_configs(db: Session, agent: StoreAgent) -> list[Any]:
    tool_ids = _agent_tool_ids(agent)
    if not tool_ids:
        return []

    tools = (
        db.query(Tools)
        .filter(
            Tools.id.in_(tool_ids),
            Tools.status == "active",
            Tools.channels.contains(["shopify"]),
        )
        .all()
    )
    return [tool.tool_config for tool in tools]


def _knowledge_base_ids(agent: StoreAgent) -> list[str]:
    knowledge_base_ids: list[str] = []
    if agent.knowledge_base_id is not None:
        knowledge_base_ids.append(str(agent.knowledge_base_id))

    tool_config = agent.tool_config if isinstance(agent.tool_config, dict) else {}
    extra_kb_ids = tool_config.get("knowledge_base_ids") or []
    if isinstance(extra_kb_ids, list):
        knowledge_base_ids.extend(str(kb_id) for kb_id in extra_kb_ids)
    return knowledge_base_ids


async def run_agent_completion(
    *,
    db: Session,
    shop: Stores,
    agent: StoreAgent,
    message: str,
    conversation_id: str | None,
    background_tasks: BackgroundTasks,
) -> dict[str, Any]:
    access_token = get_offline_access_token(db, shop.shop_domain)
    tool_configs = _load_tool_configs(db, agent)

    try:
        runtime_llm = resolve_runtime_llm_config(db, agent.llm_config or {})
    except HTTPException:
        raise
    except Exception as exc:
        logger.exception("Failed resolving LLM config for agent %s", agent.id)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to resolve LLM configuration: {exc}",
        ) from exc

    conversation_id = ensure_conversation_id(conversation_id)
    agent_id = str(agent.id)
    store_id = agent.store_id

    user_turn_count = await append_user_message(
        conversation_id=conversation_id,
        agent_id=agent_id,
        store_id=store_id,
        message=message,
    )
    memory = await load_memory(
        conversation_id=conversation_id,
        agent_id=agent_id,
        store_id=store_id,
    )
    prior_turns = memory["turns"][:-1] if memory["turns"] else []
    conversation_memory = build_memory_context(
        summary=memory["summary"],
        turns=prior_turns,
    )

    try:
        result = await playground_chat_service(
            message,
            shop.id,
            shop.shop_domain,
            access_token,
            agent.system_prompt or "",
            runtime_llm,
            _knowledge_base_ids(agent),
            tool_configs,
            conversation_memory,
        )
    except HTTPException:
        raise
    except KeyError as exc:
        raise HTTPException(
            status_code=400,
            detail=f"LLM config is missing required field: {exc}",
        ) from exc
    except Exception as exc:
        logger.exception("Chat completion failed for agent %s", agent.id)
        raise HTTPException(
            status_code=502,
            detail=f"Chat completion failed: {exc}",
        ) from exc

    answer = (result.get("answer") or "").strip()
    if not answer:
        raise HTTPException(
            status_code=502,
            detail="LLM returned an empty response.",
        )

    await append_assistant_message(
        conversation_id=conversation_id,
        agent_id=agent_id,
        store_id=store_id,
        message=answer,
    )

    if user_turn_count >= USER_TURN_THRESHOLD:
        background_tasks.add_task(
            summarize_conversation_memory,
            conversation_id,
            agent_id,
            store_id,
            runtime_llm,
        )

    return {
        "answer": answer,
        "retrieved_chunks": int(result.get("retrieved_chunks") or 0),
        "conversation_id": conversation_id,
        "agent_id": agent_id,
        "store_id": store_id,
        "model": runtime_llm.get("model"),
    }
