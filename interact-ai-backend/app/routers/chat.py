from __future__ import annotations

from typing import Optional
from uuid import UUID

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.shopify_auth import get_shop_from_id_token
from app.models.stores.stores import Stores
from app.services.chat.completion import (
    ensure_agent_is_active,
    get_merchant_agent,
    run_agent_completion,
)

router = APIRouter()


class PlaygroundChatRequest(BaseModel):
    agent_id: UUID
    message: str = Field(..., min_length=1, max_length=8000)
    conversation_id: Optional[str] = None


class PlaygroundChatResponse(BaseModel):
    answer: str
    retrieved_chunks: int
    conversation_id: str
    agent_id: str | None = None
    store_id: int | None = None
    model: str | None = None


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

    agent = get_merchant_agent(db, shop, payload.agent_id)
    ensure_agent_is_active(agent, audience="Playground")

    return await run_agent_completion(
        db=db,
        shop=shop,
        agent=agent,
        message=message,
        conversation_id=payload.conversation_id,
        background_tasks=background_tasks,
    )
