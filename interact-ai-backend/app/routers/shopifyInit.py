
import secrets
from fastapi import APIRouter, Depends, Header, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session
from datetime import datetime, timezone
from app.core.config import settings
from app.core.database import get_db
from app.models.stores.stores import Stores
from app.services.shopify_tokens.persistence import save_offline_credentials

router = APIRouter()


class ShopInstallPayload(BaseModel):
    shop_domain: str = Field(
        pattern=r"^[a-zA-Z0-9][a-zA-Z0-9-]*\.myshopify\.com$"
    )
    shop_name: str | None = None
    shop_owner_email: str | None = None
    currency: str | None = None
    timezone: str | None = None

class ShopScopesPayload(BaseModel):
    shop_domain: str
    granted_scopes: list[str]


class OfflineTokenSyncPayload(BaseModel):
    """Credentials already refreshed by the React Router Shopify library."""

    shop_domain: str = Field(
        pattern=r"^[a-zA-Z0-9][a-zA-Z0-9-]*\.myshopify\.com$"
    )
    access_token: str = Field(min_length=1)
    refresh_token: str | None = None
    expires_at: datetime | None = None
    scope: str | None = None

class CustomerDataRequestPayload(BaseModel):
    shop_domain: str
    customer_id: str | int
    data_request_id: str | int | None = None

class CustomerPrivacyPayload(BaseModel):
    shop_domain: str
    customer_id: str | int

class ShopPrivacyPayload(BaseModel):
    shop_domain: str

def verify_internal_secret(
    x_internal_secret: str = Header(default=""),
):
    expected = settings.INTERNAL_SYNC_SECRET

    if not expected or not secrets.compare_digest(
        x_internal_secret, expected
    ):
        raise HTTPException(
            status_code=401,
            detail="Unauthorized",
        )

@router.post("/shops/install")
def sync_shop_installation(
    payload: ShopInstallPayload,
    _: None = Depends(verify_internal_secret),
    db: Session = Depends(get_db),
):
    shop_domain = payload.shop_domain.lower()
    print(f"Received installation payload for shop: {payload}")
    store = db.scalar(
        select(Stores).where(Stores.shop_domain == shop_domain)
    )

    if store is None:
        store = Stores(
            shop_domain=shop_domain,
            installation_status="installed",
            shop_name=payload.shop_name,
            shop_owner_email=payload.shop_owner_email,
            currency=payload.currency,
            timezone=payload.timezone,
            installed_at=datetime.now(timezone.utc),

        )
        db.add(store)
    else:
        store.installation_status = "installed"
        store.uninstalled_at = None

        if store.installed_at is None:
            store.installed_at = datetime.now(timezone.utc)

    # Commit for BOTH new and existing stores
    try:
        db.commit()
        db.refresh(store)
    except Exception:
        db.rollback()
        raise

    print(f"Successfully saved shop: {store.shop_domain}")

    return {
        "ok": True,
        "shop_domain": store.shop_domain,
        "installation_status": store.installation_status,
    }

@router.post("/shops/offline-token")
def sync_offline_token(
    payload: OfflineTokenSyncPayload,
    _: None = Depends(verify_internal_secret),
    db: Session = Depends(get_db),
):
    """Store the offline token the Shopify library already refreshed.

    The response intentionally omits every credential.
    """
    shop_domain = payload.shop_domain.lower()
    store = db.scalar(
        select(Stores).where(Stores.shop_domain == shop_domain)
    )
    if store is None:
        raise HTTPException(status_code=404, detail="Store not found")

    save_offline_credentials(
        store,
        access_token=payload.access_token,
        refresh_token=payload.refresh_token,
        expires_at=payload.expires_at,
        scopes=payload.scope,
    )

    try:
        db.commit()
    except Exception:
        db.rollback()
        raise

    return {
        "ok": True,
        "shop_domain": store.shop_domain,
        "offline_token_present": True,
    }


@router.post("/shops/uninstall")
def sync_shop_uninstallation(
    payload: ShopInstallPayload,
    _: None = Depends(verify_internal_secret),
    db: Session = Depends(get_db),
):
    shop_domain = payload.shop_domain.lower()

    store = db.scalar(
        select(Stores).where(Stores.shop_domain == shop_domain)
    )

    if store is None:
        return {
            "ok": True,
            "shop_domain": shop_domain,
            "store_found": False,
        }

    store.installation_status = "uninstalled"
    store.uninstalled_at = datetime.now(timezone.utc)

    try:
        db.commit()
        db.refresh(store)
    except Exception:
        db.rollback()
        raise
    print(f"Successfully UNINSTALL shop: {store.shop_domain}")


    return {
        "ok": True,
        "shop_domain": store.shop_domain,
        "installation_status": store.installation_status,
    }


@router.put("/shops/scopes")
def update_shop_scopes(
    payload: ShopScopesPayload,
    _: None = Depends(verify_internal_secret),
    db: Session = Depends(get_db),
):
    shop_domain = payload.shop_domain.lower()

    store = db.scalar(
        select(Stores).where(Stores.shop_domain == shop_domain)
    )

    if store is None:
        raise HTTPException(
            status_code=404,
            detail="Store not found",
        )

    store.granted_scopes = ",".join(payload.granted_scopes)

    try:
        db.commit()
        db.refresh(store)
    except Exception:
        db.rollback()
        raise

    return {
        "ok": True,
        "shop_domain": store.shop_domain,
        "granted_scopes": payload.granted_scopes,
    }


@router.post("/privacy/shop-redact")
def redact_shop(
    payload: ShopPrivacyPayload,
    _: None = Depends(verify_internal_secret),
    db: Session = Depends(get_db),
):
    shop_domain = payload.shop_domain.lower()

    store = db.scalar(
        select(Stores).where(Stores.shop_domain == shop_domain)
    )

    # Idempotent: a retry after successful deletion is safe.
    if store is None:
        return {"ok": True, "store_found": False}

    try:
        db.delete(store)
        db.commit()
    except Exception:
        db.rollback()
        raise

    return {"ok": True, "store_deleted": True}


@router.post("/privacy/customer-redact")
def redact_customer(
    payload: CustomerPrivacyPayload,
    _: None = Depends(verify_internal_secret),
    db: Session = Depends(get_db),
):
    # TODO: Delete or redact customer-linked records in every
    # system where Interact AI stores them.
    #
    # Currently, the known Stores model has no customer records.

    return {
        "ok": True,
        "customer_records_managed": False,
    }


@router.post("/privacy/customer-data-request")
def request_customer_data(
    payload: CustomerDataRequestPayload,
    _: None = Depends(verify_internal_secret),
    db: Session = Depends(get_db),
):
    # TODO: Query and package the customer's actual records
    # from every application database or storage system.
    #
    # The known Stores model contains no customer data.

    return {
        "ok": True,
        "customer_records_managed": False,
        "data_request_id": payload.data_request_id,
    }