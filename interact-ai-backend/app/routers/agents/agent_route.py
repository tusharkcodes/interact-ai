"""Store agent APIs."""

from __future__ import annotations

import logging
from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import SessionLocal, get_db
from app.core.shopify_auth import get_shop_from_id_token
from app.models.store_agents.knowledge_base import KnowledgeBase
from app.models.store_agents.store_agent import StoreAgent
from app.models.stores.stores import Stores
from app.models.credentils import Credentials

logger = logging.getLogger(__name__)

router = APIRouter()

ALLOWED_CHANNELS = {"store-widget", "voice-widget", "both"}
ALLOWED_STATUSES = {"draft", "active", "inactive"}


class LlmConfigPayload(BaseModel):
    """Nested llm_config from the create-agent UI."""

    model: str = Field(default="default", max_length=150)
    temperature: float = Field(default=0.3, ge=0, le=2)
    api_key: str | None = None
    provider: str | None = None
    base_url: str | None = None


class CreateAgentRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    channel: str = Field(default="store-widget")
    llm_config: LlmConfigPayload = Field(default_factory=LlmConfigPayload)
    system_prompt: str | None = None
    welcome_message: str | None = None
    knowledge_base_id: UUID | None = None
    tool_ids: list[str] = Field(default_factory=list)
    status: str = Field(default="draft")
    is_default: bool = False


def _serialize_agent(
    agent: StoreAgent,
    *,
    knowledge_base_name: str | None = None,
) -> dict[str, Any]:
    tool_ids = []
    if isinstance(agent.tool_config, dict):
        raw_tools = agent.tool_config.get("tools") or []
        if isinstance(raw_tools, list):
            tool_ids = [str(tool_id) for tool_id in raw_tools]

    return {
        "id": str(agent.id),
        "store_id": agent.store_id,
        "shop_domain": agent.shop_domain,
        "name": agent.name,
        "channel": agent.channel,
        "llm_config": agent.llm_config,
        "tool_config": agent.tool_config,
        "knowledge_base_id": (
            str(agent.knowledge_base_id) if agent.knowledge_base_id else None
        ),
        "knowledge_base_name": knowledge_base_name,
        "system_prompt": agent.system_prompt,
        "welcome_message": agent.welcome_message,
        "status": agent.status,
        "is_default": agent.is_default,
        "tool_ids": tool_ids,
        "created_at": agent.created_at.isoformat() if agent.created_at else None,
        "updated_at": agent.updated_at.isoformat() if agent.updated_at else None,
    }


def llm_config(payload: LlmConfigPayload) -> dict[str, Any]:
    """
    Resolve LLM settings for agent create.
    - model == "default": load Credentials where subject == "llm"
    - otherwise: treat payload.model as a custom model name
    """
    model = (payload.model or "").strip()
    db = SessionLocal()
    try:
        if model == "default":
            credentials = (
                db.query(Credentials)
                .filter(Credentials.subject == "llm")
                .first()
            )
            if credentials is None or not isinstance(credentials.config, dict):
                raise HTTPException(
                    status_code=404,
                    detail=(
                        "Default LLM credentials not found. "
                        'Insert a credentials row with subject="llm".'
                    ),
                )

            cfg = credentials.config
            resolved_model = (
                str(cfg.get("default_model") or cfg.get("model") or "").strip()
            )
            if not resolved_model:
                raise HTTPException(
                    status_code=500,
                    detail="Default LLM credentials are missing default_model",
                )

            return {
                "mode": "default",
                "provider": cfg.get("provider"),
                "model": resolved_model,
                "temperature": payload.temperature,
                "base_url": cfg.get("base_url"),
                "api_key_source": "credentials",
                "credentials_subject": "llm",
            }

        if not model:
            raise HTTPException(
                status_code=400,
                detail="Custom model name is required",
            )

        resolved: dict[str, Any] = {
            "mode": "custom",
            "model": model,
            "temperature": payload.temperature,
            "api_key_source": "inline" if payload.api_key else "none",
        }
        if payload.api_key and payload.api_key.strip():
            resolved["api_key"] = payload.api_key.strip()
        if payload.provider and payload.provider.strip():
            resolved["provider"] = payload.provider.strip()
        if payload.base_url and payload.base_url.strip():
            resolved["base_url"] = payload.base_url.strip()
        return resolved
    finally:
        db.close()


@router.get("/list")
def list_agents(
    shop: Stores = Depends(get_shop_from_id_token),
    db: Session = Depends(get_db),
):
    """Return all agents for the authenticated shop/tenant."""
    agents = (
        db.query(StoreAgent)
        .filter(StoreAgent.store_id == shop.id)
        .order_by(StoreAgent.created_at.desc())
        .all()
    )

    kb_ids = {
        agent.knowledge_base_id
        for agent in agents
        if agent.knowledge_base_id is not None
    }
    kb_name_by_id: dict[UUID, str] = {}
    if kb_ids:
        knowledge_bases = (
            db.query(KnowledgeBase)
            .filter(
                KnowledgeBase.id.in_(kb_ids),
                KnowledgeBase.shop_id == shop.shop_domain,
            )
            .all()
        )
        kb_name_by_id = {kb.id: kb.name for kb in knowledge_bases}

    return {
        "agents": [
            _serialize_agent(
                agent,
                knowledge_base_name=kb_name_by_id.get(agent.knowledge_base_id)
                if agent.knowledge_base_id
                else None,
            )
            for agent in agents
        ]
    }

@router.get("/{agent_id}")
def get_agent_by_id(
    agent_id: UUID,
    shop: Stores = Depends(get_shop_from_id_token),
    db: Session = Depends(get_db),
):
    # 1. Fetch agent with tenant isolation
    agent = db.scalar(
        select(StoreAgent).where(
            StoreAgent.id == agent_id,
            StoreAgent.store_id == shop.id,
        )
    )

    if agent is None:
        raise HTTPException(
            status_code=404,
            detail="Agent not found or does not belong to this shop."
        )

    # 2. Fetch Knowledge Base name
    kb_name = None

    if agent.knowledge_base_id is not None:
        kb = db.scalar(
            select(KnowledgeBase).where(
                KnowledgeBase.id == agent.knowledge_base_id,
                KnowledgeBase.shop_id == shop.shop_domain,
            )
        )

        if kb is None:
            raise HTTPException(
                status_code=404,
                detail="Linked Knowledge Base is missing or inaccessible."
            )

        kb_name = kb.name

    # 3. Serialize response
    return _serialize_agent(
        agent,
        knowledge_base_name=kb_name,
    )

@router.post("/create")
def create_agent(
    payload: CreateAgentRequest,
    shop: Stores = Depends(get_shop_from_id_token),
    db: Session = Depends(get_db),
):
    """
    Verify the Shopify session token, then create a store agent.

    Offline credentials are synced when the embedded app loads. This route
    does not exchange or refresh tokens.
    """
    name = payload.name.strip()
    channel = payload.channel.strip()
    status = payload.status.strip().lower()

    if not name:
        raise HTTPException(status_code=400, detail="Agent name is required")

    existing_agent = db.scalar(
        select(StoreAgent).where(
            StoreAgent.name == name,
            StoreAgent.store_id == shop.id,
        )
    )
    
    if existing_agent:
        raise HTTPException(status_code=400, detail="Agent already exists")

    if channel not in ALLOWED_CHANNELS:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid channel. Allowed: {', '.join(sorted(ALLOWED_CHANNELS))}",
        )

    if status not in ALLOWED_STATUSES:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid status. Allowed: {', '.join(sorted(ALLOWED_STATUSES))}",
        )

    knowledge_base_id = payload.knowledge_base_id
    if knowledge_base_id is not None:
        knowledge_base = (
            db.query(KnowledgeBase)
            .filter(
                KnowledgeBase.id == knowledge_base_id,
                KnowledgeBase.shop_id == shop.shop_domain,
                KnowledgeBase.status == "active",
            )
            .first()
        )
        if knowledge_base is None:
            raise HTTPException(
                status_code=404,
                detail="Knowledge base not found for this shop",
            )

    resolved_llm_config = llm_config(payload.llm_config)

    if payload.is_default:
        (
            db.query(StoreAgent)
            .filter(
                StoreAgent.store_id == shop.id,
                StoreAgent.is_default.is_(True),
            )
            .update({"is_default": False})
        )

    agent = StoreAgent(
        store_id=shop.id,
        shop_domain=shop.shop_domain,
        name=name,
        channel=channel,
        llm_config=resolved_llm_config,
        tool_config={"tools": payload.tool_ids},
        knowledge_base_id=knowledge_base_id,
        system_prompt=payload.system_prompt,
        welcome_message=payload.welcome_message,
        status=status,
        is_default=payload.is_default,
    )

    try:
        db.add(agent)
        db.commit()
        db.refresh(agent)
    except Exception as exc:
        db.rollback()
        logger.exception("Failed creating store agent for %s", shop.shop_domain)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to create agent: {exc}",
        ) from exc

    return {
        "message": "Agent created successfully",
        "agent": _serialize_agent(agent),
        "credentials_saved": bool(shop.access_token),
    }

@router.put("/update/{agent_id}")
def update_agent(
    agent_id: UUID,
    payload: CreateAgentRequest,
    shop: Stores = Depends(get_shop_from_id_token),
    db: Session = Depends(get_db),
):
    """
    Update an existing agent.
    
    Logic:
    1. Verify Shopify session token to identify the shop (tenant).
    2. Check if the agent exists within that specific shop context.
    3. Validate all payload fields (name, channel, status, llm_config, knowledge_base_id).
    4. Perform the update and commit the transaction.
    """
    
    # --- Validation Phase 1: Basic String & Enum Checks ---
    name = payload.name.strip()
    if not name:
        raise HTTPException(status_code=400, detail="Agent name is required")

    channel = payload.channel.strip()
    if channel not in ALLOWED_CHANNELS:
        raise HTTPException(
            status_code=400, 
            detail=f"Invalid channel. Allowed: {', '.join(sorted(ALLOWED_CHANNELS))}"
        )

    status = payload.status.strip().lower()
    if status not in ALLOWED_STATUSES:
        raise HTTPException(
            status_code=400, 
            detail=f"Invalid status. Allowed: {', '.join(sorted(ALLOWED_STATUSES))}"
        )

    # --- Validation Phase 2: Knowledge Base Existence & Scope ---
    knowledge_base_id = payload.knowledge_base_id
    if knowledge_base_id is not None:
        kb = db.scalar(
            select(KnowledgeBase)
            .filter(
                KnowledgeBase.id == knowledge_base_id,
                KnowledgeBase.shop_id == shop.shop_domain,
                KnowledgeBase.status == "active",
            )
        )
        if kb is None:
            raise HTTPException(
                status_code=404, 
                detail="Knowledge base not found or inactive for this shop."
            )

    # --- Validation Phase 3: LLM Config Resolution ---
    resolved_llm_config = llm_config(payload.llm_config)

    # --- Validation Phase 4: Agent Existence Check (Tenant-Safe) ---
    existing_agent = db.scalar(
    select(StoreAgent).where(
        StoreAgent.id == agent_id,
        StoreAgent.store_id == shop.id,
    )
)
    
    if existing_agent is None:
        raise HTTPException(
            status_code=404, 
            detail="Agent not found or does not belong to this shop."
        )

    # --- Update Logic ---
    update_data = {
        "name": name,
        "channel": channel,
        "llm_config": resolved_llm_config,
        "tool_config": {"tools": payload.tool_ids},
    }

    # Conditionally add fields only if they were provided and changed (optional safety)
    if system_prompt := payload.system_prompt:
        update_data["system_prompt"] = system_prompt
    if welcome_message := payload.welcome_message:
        update_data["welcome_message"] = welcome_message
    if knowledge_base_id:
        update_data["knowledge_base_id"] = knowledge_base_id
    if status:
        update_data["status"] = status
    
    # Handle is_default carefully (e.g., if user changes it to True, unset others)
    if payload.is_default:
        existing_agent.is_default = True
        # Optional: Unset other defaults in the shop if strict singleton rule applies
        # db.query(StoreAgent).filter(
        #     StoreAgent.store_id == shop.id,
        #     StoreAgent.is_default.is_(True),
        #     StoreAgent.id != agent_id
        # ).update({"is_default": False})
    else:
        existing_agent.is_default = False

    try:
        db.commit()
        db.refresh(existing_agent)
    except Exception as exc:
        db.rollback()
        logger.exception("Failed updating store agent %s", agent_id)
        raise HTTPException(
            status_code=500, 
            detail=f"Failed to update agent: {exc}"
        ) from exc

    return {
        "message": "Agent updated successfully",
        "agent": _serialize_agent(existing_agent),
    }

@router.delete("/{agent_id}")
def delete_agent(
    agent_id: UUID,
    shop: Stores = Depends(get_shop_from_id_token),
    db: Session = Depends(get_db),
):
    """
    Delete an existing agent with strict tenant isolation.
    """

    # 1. Find agent belonging to authenticated shop
    agent = db.scalar(
        select(StoreAgent).where(
            StoreAgent.id == agent_id,
            StoreAgent.store_id == shop.id,
        )
    )

    # 2. Check existence
    if agent is None:
        raise HTTPException(
            status_code=404,
            detail="Agent not found or does not belong to this shop."
        )

    # 3. Delete agent
    try:
        db.delete(agent)
        db.commit()

    except Exception as exc:
        db.rollback()
        logger.exception("Failed deleting agent %s", agent_id)

        raise HTTPException(
            status_code=500,
            detail="Failed to delete agent."
        ) from exc

    return {
        "message": "Agent deleted successfully",
        "agent_id": str(agent_id),
    }