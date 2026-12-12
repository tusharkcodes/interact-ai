from fastapi import APIRouter, Depends

from app.models.stores.stores import Stores
from app.services.shopify_tokens.session_token import get_authenticated_store

router = APIRouter()


@router.get("/session")
def get_session(store: Stores = Depends(get_authenticated_store)):
    return {
        "authenticated": True,
        "shop": store.shop_domain,
    }


@router.post("/verify-shop")
def verify_shop(store: Stores = Depends(get_authenticated_store)):
    """Confirm the session JWT and return non-secret store status.

    Offline credentials are synced by the app server after Shopify refreshes
    its own session. This route does not exchange or return tokens.
    """
    return {
        "shop": store.shop_domain,
        "status": store.installation_status,
        "offline_token_present": bool(store.access_token),
    }
