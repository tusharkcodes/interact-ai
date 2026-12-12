"""Persist offline Shopify credentials on the Stores row.

Callers commit the SQLAlchemy session. Token values are never logged.
"""

from __future__ import annotations

from datetime import datetime

from app.models.stores.stores import Stores


def save_offline_credentials(
    store: Stores,
    *,
    access_token: str,
    refresh_token: str | None = None,
    expires_at: datetime | None = None,
    scopes: str | None = None,
) -> None:
    if not access_token:
        raise ValueError("Offline access token is required")

    store.access_token = access_token
    if refresh_token:
        store.refresh_token = refresh_token
    if expires_at is not None:
        store.token_expires_at = expires_at
    if scopes:
        store.granted_scopes = scopes
