"""Validate the merchant session JWT sent by the embedded app.

This token identifies the shop. It is not an Admin API access token and must
not be returned to the browser as one.
"""

from __future__ import annotations

from urllib.parse import urlparse

import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.models.stores.stores import Stores

_bearer = HTTPBearer()


def validate_session_token(token: str) -> dict:
    """Verify the App Bridge session JWT and return its claims."""
    try:
        claims = jwt.decode(
            token,
            settings.SHOPIFY_CLIENT_SECRET,
            algorithms=["HS256"],
            audience=settings.SHOPIFY_CLIENT_ID,
            options={"require": ["exp", "nbf", "aud", "iss", "dest"]},
        )
    except jwt.InvalidTokenError as exc:
        raise HTTPException(
            status_code=401,
            detail="Invalid Shopify session token",
            headers={"X-Shopify-Retry-Invalid-Session-Request": "1"},
        ) from exc

    try:
        issuer = urlparse(claims["iss"])
        destination = urlparse(claims["dest"])
        shop = destination.hostname
    except (KeyError, TypeError, ValueError) as exc:
        raise HTTPException(
            status_code=401,
            detail="Invalid Shopify session token",
            headers={"X-Shopify-Retry-Invalid-Session-Request": "1"},
        ) from exc

    if (
        destination.scheme != "https"
        or not shop
        or not shop.endswith(".myshopify.com")
        or shop.count(".") != 2
        or issuer.hostname != shop
        or issuer.path.rstrip("/") != "/admin"
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid Shopify session token",
            headers={"X-Shopify-Retry-Invalid-Session-Request": "1"},
        )

    return claims


def shop_domain_from_claims(claims: dict) -> str:
    return urlparse(claims["dest"]).hostname


def get_authenticated_store(
    credentials: HTTPAuthorizationCredentials = Depends(_bearer),
    db: Session = Depends(get_db),
) -> Stores:
    """FastAPI dependency: authenticate the merchant and load the store row."""
    claims = validate_session_token(credentials.credentials)
    shop_domain = shop_domain_from_claims(claims)

    store = (
        db.query(Stores)
        .filter(Stores.shop_domain == shop_domain)
        .first()
    )
    if store is None:
        raise HTTPException(status_code=403, detail="Store not found in database")
    return store
