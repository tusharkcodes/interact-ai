"""Backward-compatible Shopify auth helpers.

Token logic lives in app.services.shopify_tokens. Routes should depend on
get_authenticated_store and request offline or online tokens from that package.
"""

from app.services.shopify_tokens.session_token import (
    get_authenticated_store,
    validate_session_token,
)

# Existing routes import this name.
get_shop_from_id_token = get_authenticated_store

__all__ = [
    "get_authenticated_store",
    "get_shop_from_id_token",
    "validate_session_token",
]
