"""Read the shop's offline access token for Admin API calls and background jobs."""

from __future__ import annotations

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.stores.stores import Stores
from app.services.shopify_tokens.refresh import (
    is_access_token_expiring,
    refresh_offline_access_token,
)


def get_offline_access_token(db: Session, shop_domain: str) -> str:
    """Return a usable offline access token, refreshing it when it is near expiry."""
    store = (
        db.query(Stores)
        .filter(Stores.shop_domain == shop_domain)
        .first()
    )
    if store is None:
        raise HTTPException(status_code=404, detail="Store not found")
    if store.installation_status == "uninstalled":
        raise HTTPException(status_code=409, detail="Shop is uninstalled")
    if not store.access_token:
        raise HTTPException(
            status_code=409,
            detail="Offline Shopify credentials are not synced yet. Open the app so the session can sync.",
        )
    if is_access_token_expiring(store):
        return refresh_offline_access_token(db, shop_domain)
    return store.access_token
