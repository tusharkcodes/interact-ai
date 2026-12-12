from __future__ import annotations

import asyncio
import logging
from typing import Any, Optional
from uuid import UUID
from enum import Enum


from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from app.core.shopify_auth import get_shop_from_id_token

from app.core.database import get_db
from app.models.credentils import Credentials
from app.models.store_agents.store_agent import StoreAgent
from app.models.stores.stores import Stores
from app.models.tools import Tools
from app.services.shopify_tokens import get_offline_access_token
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

logger = logging.getLogger(__name__)

router = APIRouter()

# Temporary hard-coded store filter used by the current playground path.
_PLAYGROUND_STORE_ID = 1


class PlaygroundChatRequest(BaseModel):
    agent_id: UUID
    message: str = Field(..., min_length=1, max_length=8000)
    conversation_id: Optional[str] = None


class PlaygroundChatResponse(BaseModel):
    answer: str
    retrieved_chunks: int
    conversation_id: str
    agent_id: str | None = None
    model: str | None = None


class ToolStatus(str, Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    ABANDONED = "abonded"


def _resolve_runtime_llm_config(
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

    # Default / credentials-backed agents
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

    # Custom / inline key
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


@router.post("/completion", response_model=PlaygroundChatResponse)
async def playground_chat(
    payload: PlaygroundChatRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    shop: Stores = Depends(get_shop_from_id_token),
):
    message = payload.message.strip()
    if not message:
        raise HTTPException(
            status_code=400,
            detail="Message is required and cannot be empty.",
        )

    agent = (
        db.query(StoreAgent)
        .filter(
            StoreAgent.id == payload.agent_id,
            StoreAgent.store_id == _PLAYGROUND_STORE_ID,
        )
        .first()
    )

    if agent is None:
        # Distinguish missing vs belonging to another shop
        any_agent = (
            db.query(StoreAgent).filter(StoreAgent.id == payload.agent_id).first()
        )
        if any_agent is None:
            raise HTTPException(
                status_code=404,
                detail=f"Agent not found for id={payload.agent_id}.",
            )
        raise HTTPException(
            status_code=403,
            detail="Agent exists but does not belong to this shop.",
        )

    status = (agent.status or "").strip().lower()
    if status == "draft":
        raise HTTPException(
            status_code=409,
            detail=(
                f'Agent "{agent.name}" is in draft status. '
                "Set status to active before using Playground."
            ),
        )
    if status == "inactive":
        raise HTTPException(
            status_code=409,
            detail=(
                f'Agent "{agent.name}" is inactive. '
                "Activate the agent before chatting."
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
    
    access_token = get_offline_access_token(db, shop.shop_domain)
    tool_ids = agent.tool_config

    tools = (
        db.query(Tools)
        .filter(
            Tools.id.in_(tool_ids),
            Tools.status == ToolStatus.ACTIVE,
            Tools.channels.contains(["shopify"])
        )
        .all()
    )

    tool_configs = [
        tool.tool_config
        for tool in tools
    ]


    try:
        runtime_llm = _resolve_runtime_llm_config(db, agent.llm_config or {})
    except HTTPException:
        raise
    except Exception as exc:
        logger.exception("Failed resolving LLM config for agent %s", agent.id)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to resolve LLM configuration: {exc}",
        ) from exc

    knowledge_base_ids: list[str] = []
    if agent.knowledge_base_id is not None:
        knowledge_base_ids.append(str(agent.knowledge_base_id))

    tool_config = agent.tool_config if isinstance(agent.tool_config, dict) else {}
    extra_kb_ids = tool_config.get("knowledge_base_ids") or []
    if isinstance(extra_kb_ids, list):
        knowledge_base_ids.extend(str(kb_id) for kb_id in extra_kb_ids)

    conversation_id = ensure_conversation_id(payload.conversation_id)
    agent_id = str(agent.id)
    store_id = agent.store_id

    # Short buffer + Redis summary (exact key lookup).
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
    # Exclude the user turn we just appended so the model sees prior history only.
    prior_turns = memory["turns"][:-1] if memory["turns"] else []
    conversation_memory = build_memory_context(
        summary=memory["summary"],
        turns=prior_turns,
    )

    try:
        result = await playground_chat_service(
            message,
            _PLAYGROUND_STORE_ID,
            shop.shop_domain,
            access_token,
            agent.system_prompt or "",
            runtime_llm,
            knowledge_base_ids,
            tool_configs,
            conversation_memory
        )
    except HTTPException:
        raise
    except KeyError as exc:
        raise HTTPException(
            status_code=400,
            detail=f"LLM config is missing required field: {exc}",
        ) from exc
    except Exception as exc:
        logger.exception("Playground chat failed for agent %s", agent.id)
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

    # Summarize in the background after the response is sent — no latency hit.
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
        "model": runtime_llm.get("model"),
    }
