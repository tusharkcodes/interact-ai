
from fastapi import APIRouter, Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.core.shopify_auth import (
    get_shop_from_id_token,
    exchange_for_offline_token,
)

router = APIRouter()


@router.get("/session")
def get_session(shop: str = Depends(get_shop_from_id_token)):
    return {
        "authenticated": True,
        "shop": shop,
    }


@router.post("/exchange")
def exchange_token(
    credentials: HTTPAuthorizationCredentials = Depends(HTTPBearer()),
):
    from app.core.shopify_auth import get_shop_from_id_token

    # Validate the ID token before using its shop identity.
    shop = get_shop_from_id_token(credentials)

    token_data = exchange_for_offline_token(
        shop=shop,
        id_token=credentials.credentials,
    )

    # TODO: persist token_data securely in PostgreSQL.
    # Do not return access_token or refresh_token to the browser.

    return {
        "authenticated": True,
        "shop": shop,
        "scopes": token_data.get("scope"),
    }
