"""Store agent APIs."""

from __future__ import annotations

import logging
from datetime import datetime, timedelta, timezone
from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import SessionLocal, get_db
from app.core.shopify_auth import (
    exchange_for_offline_token,
    get_shop_from_id_token,
)
from app.models.store_agents.knowledge_base import KnowledgeBase
from app.models.store_agents.store_agent import StoreAgent
from app.models.stores.stores import Stores
from app.models.credentils import Credentials

logger = logging.getLogger(__name__)

router = APIRouter()
bearer = HTTPBearer()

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


def _persist_store_credentials(
    store: Stores,
    token_data: dict[str, Any],
) -> None:
    """Save Shopify offline access credentials on the store row."""
    access_token = token_data.get("access_token")
    if not access_token:
        raise HTTPException(
            status_code=502,
            detail="Shopify token exchange did not return an access_token",
        )

    store.access_token = access_token
    store.refresh_token = token_data.get("refresh_token") or store.refresh_token

    scope = token_data.get("scope")
    if scope:
        store.granted_scopes = scope

    expires_in = token_data.get("expires_in")
    if expires_in is not None:
        try:
            store.token_expires_at = datetime.now(timezone.utc) + timedelta(
                seconds=int(expires_in)
            )
        except (TypeError, ValueError):
            store.token_expires_at = None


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
    # print("list_agents ----->", shop.id)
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


@router.post("/create")
def create_agent(
    payload: CreateAgentRequest,
    shop: Stores = Depends(get_shop_from_id_token),
    shopify_auth: HTTPAuthorizationCredentials = Depends(bearer),
    db: Session = Depends(get_db),
):
    """
    Verify Shopify session token, exchange for an offline access token,
    persist store credentials, then create a store agent.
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

    # Exchange session id_token -> offline access token and store credentials.
    try:
        token_data = exchange_for_offline_token(
            shop=shop.shop_domain,
            id_token=shopify_auth.credentials,
        )
        _persist_store_credentials(shop, token_data)
    except HTTPException:
        raise
    except Exception as exc:
        logger.exception(
            "Failed exchanging Shopify offline token for %s",
            shop.shop_domain,
        )
        raise HTTPException(
            status_code=502,
            detail=f"Failed to exchange Shopify access token: {exc}",
        ) from exc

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
        "credentials_saved": True,
    }
