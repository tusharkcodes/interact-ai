"""Widget customization APIs."""

from __future__ import annotations

import logging
from typing import Any

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.shopify_auth import get_shop_from_id_token
from app.models.stores.stores import Stores
from app.models.widgetSettings import WidgetSettings
from app.routers.shopifyInit import verify_internal_secret
from app.services.chat.completion import get_store_by_domain

logger = logging.getLogger(__name__)

router = APIRouter()

ALLOWED_CHANNELS = {"shopify", "store-widget", "voice-widget"}
DEFAULT_CHANNEL = "store-widget"

DEFAULT_WIDGET_CONFIGS: dict[str, Any] = {
    "appearance": {
        "colors": {
            "theme": "light",
            "primary": "#111111",
            "background": "#ffffff",
            "headerBackground": "#ffffff",
            "headerText": "#111111",
            "accent": "#16a34a",
        },
        "typography": {
            "fontFamily": "Inter, sans-serif",
            "fontSize": 14,
            "fontWeight": "400",
        },
        "dimensions": {
            "width": 360,
            "height": 520,
            "borderRadius": 16,
        },
        "position": {
            "placement": "bottom-right",
            "offsetX": 20,
            "offsetY": 20,
        },
        "header": {
            "title": "Chat with us",
            "subtitle": "We usually reply in a few minutes",
            "showClose": True,
        },
    },
    "messages": {
        "user": {
            "background": "#111111",
            "text": "#ffffff",
            "borderRadius": 16,
        },
        "agent": {
            "background": "#f3f4f6",
            "text": "#111111",
            "borderRadius": 16,
        },
        "timestamps": {
            "enabled": True,
            "format": "12h",
        },
        "typing": {
            "enabled": True,
            "style": "dots",
            "text": "Thinking…",
        },
    },
    "behavior": {
        "animation": {
            "open": "slide",
            "close": "slide",
        },
        "welcomePopup": {
            "enabled": True,
            "text": "Hi! Need help finding something?",
        },
    },
    "content": {
        "welcomeMessage": {
            "enabled": True,
            "text": "Hi! How can I help you today?",
        },
        "suggestions": {
            "enabled": True,
        },
    },
}


class CreateWidgetSettingsRequest(BaseModel):
    channel: str = Field(default=DEFAULT_CHANNEL, max_length=100)
    configs: dict[str, Any] = Field(default_factory=dict)


def _normalize_channel(channel: str | None) -> str:
    value = (channel or DEFAULT_CHANNEL).strip().lower()
    if value not in ALLOWED_CHANNELS:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid channel. Allowed: {', '.join(sorted(ALLOWED_CHANNELS))}",
        )
    return value


def _merge_dict(defaults: dict[str, Any], saved: Any) -> dict[str, Any]:
    source = saved if isinstance(saved, dict) else {}
    merged: dict[str, Any] = {}
    for key, default_value in defaults.items():
        saved_value = source.get(key, default_value)
        if isinstance(default_value, dict):
            merged[key] = _merge_dict(default_value, saved_value)
        else:
            merged[key] = saved_value
    for key, saved_value in source.items():
        if key not in merged:
            merged[key] = saved_value
    return merged


def _merged_widget_configs(saved: Any) -> dict[str, Any]:
    return _merge_dict(DEFAULT_WIDGET_CONFIGS, saved)


def _normalize_shop_domain(shop_domain: str | None) -> str:
    value = (shop_domain or "").strip().lower()
    if not value.endswith(".myshopify.com"):
        raise HTTPException(status_code=400, detail="Invalid shop domain.")
    return value


def _serialize_widget_settings(row: WidgetSettings) -> dict[str, Any]:
    return {
        "id": row.id,
        "store_id": row.store_id,
        "channel": row.channel,
        "configs": row.configs or {},
        "created_at": row.created_at.isoformat() if row.created_at else None,
        "updated_at": row.updated_at.isoformat() if row.updated_at else None,
    }


@router.get("/storefront/customization")
def get_storefront_widget_settings(
    shop_domain: str,
    channel: str = DEFAULT_CHANNEL,
    db: Session = Depends(get_db),
    _: None = Depends(verify_internal_secret),
):
    """Load saved widget customization for the storefront using shop domain."""
    resolved_shop = _normalize_shop_domain(shop_domain)
    resolved_channel = _normalize_channel(channel)
    store = get_store_by_domain(db, resolved_shop)
    row = (
        db.query(WidgetSettings)
        .filter(
            WidgetSettings.store_id == store.id,
            WidgetSettings.channel == resolved_channel,
        )
        .first()
    )
    configs = _merged_widget_configs(
        row.configs if row is not None else DEFAULT_WIDGET_CONFIGS
    )
    if row is None:
        return {
            "widget_settings": {
                "id": None,
                "store_id": store.id,
                "channel": resolved_channel,
                "configs": configs,
                "created_at": None,
                "updated_at": None,
            }
        }

    payload = _serialize_widget_settings(row)
    payload["configs"] = configs
    return {"widget_settings": payload}


@router.get("/customization")
def get_widget_settings(
    channel: str = DEFAULT_CHANNEL,
    shop: Stores = Depends(get_shop_from_id_token),
    db: Session = Depends(get_db),
):
    """Load saved widget customization for the authenticated shop."""
    resolved_channel = _normalize_channel(channel)
    row = (
        db.query(WidgetSettings)
        .filter(
            WidgetSettings.store_id == shop.id,
            WidgetSettings.channel == resolved_channel,
        )
        .first()
    )
    if row is None:
        return {
            "widget_settings": {
                "id": None,
                "store_id": shop.id,
                "channel": resolved_channel,
                "configs": DEFAULT_WIDGET_CONFIGS,
                "created_at": None,
                "updated_at": None,
            }
        }

    configs = row.configs if isinstance(row.configs, dict) and row.configs else DEFAULT_WIDGET_CONFIGS
    payload = _serialize_widget_settings(row)
    payload["configs"] = configs
    return {"widget_settings": payload}


@router.post("/customization")
def create_widget_settings(
    payload: CreateWidgetSettingsRequest,
    shop: Stores = Depends(get_shop_from_id_token),
    db: Session = Depends(get_db),
):
    """
    Verify the Shopify session token, then save widget customization.

    store_id comes from the authenticated shop. Existing rows for the same
    shop and channel are updated so this POST can be reused by the UI.
    """
    channel = _normalize_channel(payload.channel)

    if not isinstance(payload.configs, dict):
        raise HTTPException(status_code=400, detail="configs must be an object")

    row = (
        db.query(WidgetSettings)
        .filter(
            WidgetSettings.store_id == shop.id,
            WidgetSettings.channel == channel,
        )
        .first()
    )

    try:
        if row is None:
            row = WidgetSettings(
                store_id=shop.id,
                channel=channel,
                configs=payload.configs,
            )
            db.add(row)
        else:
            row.configs = payload.configs

        db.commit()
        db.refresh(row)
    except Exception as exc:
        db.rollback()
        logger.exception(
            "Failed saving widget settings for %s",
            shop.shop_domain,
        )
        raise HTTPException(
            status_code=500,
            detail=f"Failed to save widget customization: {exc}",
        ) from exc

    return {
        "message": "Widget customization saved successfully",
        "widget_settings": _serialize_widget_settings(row),
    }
