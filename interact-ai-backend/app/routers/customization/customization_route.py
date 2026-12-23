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


def _as_config_dict(value: Any) -> dict[str, Any]:
    return value if isinstance(value, dict) else {}


def _get_shop_widget_settings(
    db: Session,
    store_id: int,
    channel: str,
) -> WidgetSettings | None:
    return (
        db.query(WidgetSettings)
        .filter(
            WidgetSettings.store_id == store_id,
            WidgetSettings.channel == channel,
        )
        .first()
    )


def _get_default_widget_settings(
    db: Session,
    channel: str,
) -> WidgetSettings | None:
    return (
        db.query(WidgetSettings)
        .filter(
            WidgetSettings.store_id.is_(None),
            WidgetSettings.channel == channel,
        )
        .first()
    )


def _resolve_widget_settings(
    db: Session,
    store_id: int,
    channel: str,
) -> tuple[WidgetSettings | None, dict[str, Any]]:
    default_row = _get_default_widget_settings(db, channel)
    default_configs = _as_config_dict(default_row.configs if default_row else None)
    shop_row = _get_shop_widget_settings(db, store_id, channel)
    if shop_row is None:
        return None, default_configs

    shop_configs = _as_config_dict(shop_row.configs)
    if default_configs:
        return shop_row, _merge_dict(default_configs, shop_configs)
    return shop_row, shop_configs


def _widget_settings_payload(
    store_id: int,
    channel: str,
    row: WidgetSettings | None,
    configs: dict[str, Any],
) -> dict[str, Any]:
    if row is None:
        return {
            "widget_settings": {
                "id": None,
                "store_id": store_id,
                "channel": channel,
                "configs": configs,
                "created_at": None,
                "updated_at": None,
            }
        }

    payload = _serialize_widget_settings(row)
    payload["configs"] = configs
    return {"widget_settings": payload}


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
    row, configs = _resolve_widget_settings(db, store.id, resolved_channel)
    return _widget_settings_payload(store.id, resolved_channel, row, configs)


@router.get("/customization")
def get_widget_settings(
    channel: str = DEFAULT_CHANNEL,
    shop: Stores = Depends(get_shop_from_id_token),
    db: Session = Depends(get_db),
):
    """Load saved widget customization for the authenticated shop."""
    resolved_channel = _normalize_channel(channel)
    row, configs = _resolve_widget_settings(db, shop.id, resolved_channel)
    return _widget_settings_payload(shop.id, resolved_channel, row, configs)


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

    row = _get_shop_widget_settings(db, shop.id, channel)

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
