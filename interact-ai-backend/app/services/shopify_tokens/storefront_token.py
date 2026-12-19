"""Create and reuse a shop Storefront API token for cart tools.

Product and collection tools keep using the offline Admin token. This helper
is called only when a cart tool needs Storefront API access.
"""

from __future__ import annotations

import logging

import requests
from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.stores.stores import Stores
from app.services.shopify_tokens.offline_token import get_offline_access_token

logger = logging.getLogger(__name__)

STOREFRONT_TOKEN_TITLE = "Interact AI cart"
SHOPIFY_API_VERSION = "2026-10"

_LIST_TOKENS_QUERY = """
query StorefrontAccessTokens {
  shop {
    storefrontAccessTokens(first: 50) {
      nodes {
        title
        accessToken
      }
    }
  }
}
"""

_CREATE_TOKEN_MUTATION = """
mutation StorefrontAccessTokenCreate($input: StorefrontAccessTokenInput!) {
  storefrontAccessTokenCreate(input: $input) {
    userErrors {
      field
      message
    }
    storefrontAccessToken {
      accessToken
      title
    }
  }
}
"""


def get_storefront_access_token(db: Session, shop_domain: str) -> str:
    """Return a stored Storefront token, creating one with the Admin token if needed."""
    store = (
        db.query(Stores)
        .filter(Stores.shop_domain == shop_domain)
        .first()
    )
    if store is None:
        raise HTTPException(status_code=404, detail="Store not found")
    if store.installation_status == "uninstalled":
        raise HTTPException(status_code=409, detail="Shop is uninstalled")
    if store.storefront_access_token:
        return store.storefront_access_token

    admin_token = get_offline_access_token(db, shop_domain)
    token = _find_existing_token(shop_domain, admin_token) or _create_token(
        shop_domain,
        admin_token,
    )
    store.storefront_access_token = token
    db.add(store)
    db.commit()
    db.refresh(store)
    return token


def _admin_graphql(shop_domain: str, admin_token: str, query: str, variables: dict | None = None) -> dict:
    try:
        response = requests.post(
            f"https://{shop_domain}/admin/api/{SHOPIFY_API_VERSION}/graphql.json",
            headers={
                "Content-Type": "application/json",
                "X-Shopify-Access-Token": admin_token,
            },
            json={"query": query, "variables": variables or {}},
            timeout=20,
        )
        response.raise_for_status()
        payload = response.json()
    except (requests.RequestException, ValueError) as exc:
        logger.exception("Storefront token Admin API request failed for %s", shop_domain)
        raise HTTPException(
            status_code=502,
            detail="Could not create a Shopify Storefront access token.",
        ) from exc

    if payload.get("errors"):
        logger.warning(
            "Storefront token Admin GraphQL errors for %s",
            shop_domain,
        )
        raise HTTPException(
            status_code=502,
            detail="Shopify rejected the Storefront access token request.",
        )
    return payload.get("data") or {}


def _find_existing_token(shop_domain: str, admin_token: str) -> str | None:
    try:
        data = _admin_graphql(shop_domain, admin_token, _LIST_TOKENS_QUERY)
    except HTTPException:
        return None

    nodes = (
        ((data.get("shop") or {}).get("storefrontAccessTokens") or {}).get("nodes")
        or []
    )
    for node in nodes:
        if (
            isinstance(node, dict)
            and node.get("title") == STOREFRONT_TOKEN_TITLE
            and node.get("accessToken")
        ):
            return str(node["accessToken"])
    return None


def _create_token(shop_domain: str, admin_token: str) -> str:
    data = _admin_graphql(
        shop_domain,
        admin_token,
        _CREATE_TOKEN_MUTATION,
        {"input": {"title": STOREFRONT_TOKEN_TITLE}},
    )
    result = data.get("storefrontAccessTokenCreate") or {}
    user_errors = result.get("userErrors") or []
    if user_errors:
        logger.warning(
            "Storefront token create failed for %s: %s",
            shop_domain,
            user_errors,
        )
        raise HTTPException(
            status_code=409,
            detail=(
                "Could not create a Storefront access token. "
                "Reinstall the app so the new Storefront scopes are granted."
            ),
        )

    token = ((result.get("storefrontAccessToken") or {}).get("accessToken") or "").strip()
    if not token:
        raise HTTPException(
            status_code=502,
            detail="Shopify did not return a Storefront access token.",
        )
    return token
