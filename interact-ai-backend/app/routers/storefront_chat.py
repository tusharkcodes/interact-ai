from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.routers.shopifyInit import verify_internal_secret
from app.services.chat.completion import (
    ensure_agent_is_active,
    get_store_by_domain,
    get_storefront_chat_agent,
    run_agent_completion,
)

router = APIRouter()


class StorefrontChatRequest(BaseModel):
    shop_domain: str = Field(
        ...,
        pattern=r"^[a-zA-Z0-9][a-zA-Z0-9-]*\.myshopify\.com$",
    )
    message: str = Field(..., min_length=1, max_length=8000)
    conversation_id: Optional[str] = None


class StorefrontChatResponse(BaseModel):
    answer: str
    retrieved_chunks: int
    conversation_id: str
    agent_id: str | None = None
    store_id: int | None = None
    model: str | None = None


@router.post("/storefront/chat", response_model=StorefrontChatResponse)
async def storefront_chat(
    payload: StorefrontChatRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    _: None = Depends(verify_internal_secret),
):
    shop_domain = payload.shop_domain.strip().lower()
    message = payload.message.strip()
    if not message:
        raise HTTPException(
            status_code=400,
            detail="Message is required and cannot be empty.",
        )

    store = get_store_by_domain(db, shop_domain)
    agent = get_storefront_chat_agent(db, store)
    ensure_agent_is_active(agent, audience="storefront chat")

    return await run_agent_completion(
        db=db,
        shop=store,
        agent=agent,
        message=message,
        conversation_id=payload.conversation_id,
        background_tasks=background_tasks,
    )
