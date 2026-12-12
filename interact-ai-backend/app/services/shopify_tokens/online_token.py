"""Exchange a session JWT for an online access token.

Online tokens follow the logged-in staff member's Shopify permissions.
They are request-scoped and are never written to the Stores table.
"""

from __future__ import annotations

import logging
from typing import Any

import requests
from fastapi import HTTPException

from app.core.config import settings

logger = logging.getLogger(__name__)


def get_online_access_token(shop_domain: str, session_token: str) -> dict[str, Any]:
    """Return the online token payload for this staff session.

    The caller must not send access_token or refresh_token to the browser.
    """
    if not session_token:
        raise HTTPException(status_code=401, detail="Shopify session token is required")

    try:
        response = requests.post(
            f"https://{shop_domain}/admin/oauth/access_token",
            data={
                "client_id": settings.SHOPIFY_CLIENT_ID,
                "client_secret": settings.SHOPIFY_CLIENT_SECRET,
                "grant_type": "urn:ietf:params:oauth:grant-type:token-exchange",
                "subject_token": session_token,
                "subject_token_type": "urn:ietf:params:oauth:token-type:id_token",
                "requested_token_type": "urn:shopify:params:oauth:token-type:online-access-token",
            },
            timeout=15,
        )
    except requests.RequestException as exc:
        logger.exception("Online token exchange failed for %s", shop_domain)
        raise HTTPException(
            status_code=502,
            detail="Shopify online token exchange failed",
        ) from exc

    try:
        response.raise_for_status()
        payload = response.json()
    except (requests.HTTPError, ValueError) as exc:
        logger.warning(
            "Shopify online token exchange rejected for %s (status %s)",
            shop_domain,
            getattr(response, "status_code", "unknown"),
        )
        raise HTTPException(
            status_code=502,
            detail="Shopify online token exchange failed",
        ) from exc

    if not payload.get("access_token"):
        raise HTTPException(
            status_code=502,
            detail="Shopify online token exchange returned no access token",
        )

    return {
        "access_token": payload["access_token"],
        "expires_in": payload.get("expires_in"),
        "scope": payload.get("scope"),
        "associated_user": payload.get("associated_user"),
        "associated_user_scope": payload.get("associated_user_scope"),
    }
