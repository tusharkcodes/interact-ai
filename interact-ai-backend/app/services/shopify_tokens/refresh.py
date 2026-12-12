"""Refresh an expiring offline access token stored for a shop.

Merchant admin requests do not use this. The React Router library refreshes
its Prisma session, then syncs the result here. This path is the fallback for
storefront chat and background jobs, which never pass through that library.

A per-shop Redis lock stops two workers from rotating the same refresh token.
"""

from __future__ import annotations

import logging
import time
from datetime import datetime, timedelta, timezone

import redis
import requests
from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.stores.stores import Stores
from app.services.shopify_tokens.persistence import save_offline_credentials

logger = logging.getLogger(__name__)

EXPIRY_SKEW_SECONDS = 120
_LOCK_TTL_SECONDS = 20
_LOCK_WAIT_ATTEMPTS = 10
_LOCK_WAIT_SECONDS = 0.2

_redis = redis.Redis.from_url(settings.REDIS_URL, decode_responses=True)


def _as_utc(value: datetime) -> datetime:
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)


def is_access_token_expiring(
    store: Stores,
    skew_seconds: int = EXPIRY_SKEW_SECONDS,
) -> bool:
    """True when the stored offline token expires inside the skew window.

    A null expiry means a non-expiring legacy token and is treated as still valid.
    """
    if not store.token_expires_at:
        return False
    return _as_utc(store.token_expires_at) <= datetime.now(timezone.utc) + timedelta(
        seconds=skew_seconds
    )


def _lock_key(shop_domain: str) -> str:
    return f"shopify:offline-refresh:{shop_domain}"


def _load_store(db: Session, shop_domain: str) -> Stores:
    store = (
        db.query(Stores)
        .filter(Stores.shop_domain == shop_domain)
        .first()
    )
    if store is None:
        raise HTTPException(status_code=404, detail="Store not found")
    return store


def _request_refresh(shop_domain: str, refresh_token: str) -> dict:
    try:
        response = requests.post(
            f"https://{shop_domain}/admin/oauth/access_token",
            data={
                "client_id": settings.SHOPIFY_CLIENT_ID,
                "client_secret": settings.SHOPIFY_CLIENT_SECRET,
                "grant_type": "refresh_token",
                "refresh_token": refresh_token,
            },
            timeout=15,
        )
    except requests.RequestException as exc:
        logger.exception("Shopify token refresh request failed for %s", shop_domain)
        raise HTTPException(
            status_code=502,
            detail="Shopify token refresh request failed",
        ) from exc

    if response.status_code == 401 or response.status_code == 400:
        logger.warning(
            "Shopify rejected the offline refresh token for %s (status %s)",
            shop_domain,
            response.status_code,
        )
        raise HTTPException(
            status_code=401,
            detail="Offline Shopify credentials must be synced again by opening the app",
        )

    try:
        response.raise_for_status()
        payload = response.json()
    except (requests.HTTPError, ValueError) as exc:
        logger.exception("Shopify token refresh returned an invalid response for %s", shop_domain)
        raise HTTPException(
            status_code=502,
            detail="Shopify token refresh failed",
        ) from exc

    if not payload.get("access_token") or payload.get("expires_in") is None:
        raise HTTPException(
            status_code=502,
            detail="Shopify token refresh returned an incomplete credential",
        )
    return payload


def refresh_offline_access_token(db: Session, shop_domain: str) -> str:
    """Rotate the offline token for one shop and return the new access token."""
    lock_key = _lock_key(shop_domain)
    acquired = _redis.set(lock_key, "1", nx=True, ex=_LOCK_TTL_SECONDS)
    if not acquired:
        for _ in range(_LOCK_WAIT_ATTEMPTS):
            time.sleep(_LOCK_WAIT_SECONDS)
            db.expire_all()
            store = _load_store(db, shop_domain)
            if store.access_token and not is_access_token_expiring(store):
                return store.access_token
        raise HTTPException(
            status_code=503,
            detail="Offline token refresh is already in progress",
        )

    try:
        store = _load_store(db, shop_domain)
        db.refresh(store)
        if store.access_token and not is_access_token_expiring(store):
            return store.access_token
        if not store.refresh_token:
            raise HTTPException(
                status_code=401,
                detail="Offline Shopify credentials must be synced again by opening the app",
            )

        payload = _request_refresh(shop_domain, store.refresh_token)
        expires_at = datetime.now(timezone.utc) + timedelta(seconds=int(payload["expires_in"]))
        save_offline_credentials(
            store,
            access_token=payload["access_token"],
            refresh_token=payload.get("refresh_token"),
            expires_at=expires_at,
            scopes=payload.get("scope"),
        )
        db.commit()
        db.refresh(store)
        logger.info("Refreshed offline Shopify credentials for %s", shop_domain)
        return store.access_token
    except HTTPException:
        db.rollback()
        raise
    except Exception:
        db.rollback()
        logger.exception("Failed refreshing offline Shopify credentials for %s", shop_domain)
        raise
    finally:
        _redis.delete(lock_key)
