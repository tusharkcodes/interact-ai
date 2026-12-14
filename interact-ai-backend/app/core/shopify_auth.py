
import os
from urllib.parse import urlparse

import jwt
from sqlalchemy.orm import Session
from app.core.database import get_db
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
import requests
from app.models.stores.stores import Stores
from app.core.config import settings
SHOPIFY_CLIENT_ID = settings.SHOPIFY_CLIENT_ID
SHOPIFY_CLIENT_SECRET = settings.SHOPIFY_CLIENT_SECRET

bearer = HTTPBearer()


def get_shop_from_id_token(
    credentials: HTTPAuthorizationCredentials = Depends(bearer),
    db: Session = Depends(get_db),
) -> str:
    # The backend must verify the JWT signature and claims before trusting the shop identity.
    token = credentials.credentials

    header = jwt.get_unverified_header(token)

    try:
        claims = jwt.decode(
            token,
            SHOPIFY_CLIENT_SECRET,
            algorithms=["HS256"],
            audience=SHOPIFY_CLIENT_ID,
            options={"require": ["exp", "nbf", "aud", "iss", "dest"]},
        )

        issuer = urlparse(claims["iss"])
        destination = urlparse(claims["dest"])

        shop = destination.hostname

        if (
            destination.scheme != "https"
            or not shop
            or not shop.endswith(".myshopify.com")
            or shop.count(".") != 2
            or issuer.hostname != shop
            or issuer.path.rstrip("/") != "/admin"
        ):
            raise ValueError("Invalid Shopify issuer or destination")
        
        store = db.query(Stores).filter(
        Stores.shop_domain == shop).first()


        if not store:
            raise HTTPException(
                status_code=403,
                detail="Store not found in database"
            )

        return store

    except (jwt.InvalidTokenError, ValueError, KeyError):
        raise HTTPException(
            status_code=401,
            detail=f"Invalid Shopify session token: {str(e)}",
            headers={
                "X-Shopify-Retry-Invalid-Session-Request": "1"
            },
        )


def exchange_for_offline_token(shop: str, id_token: str) -> dict:
    response = requests.post(
        f"https://{shop}/admin/oauth/access_token",
        data={
            "client_id": SHOPIFY_CLIENT_ID,
            "client_secret": SHOPIFY_CLIENT_SECRET,
            "grant_type": "urn:ietf:params:oauth:grant-type:token-exchange",
            "subject_token": id_token,
            "subject_token_type": "urn:ietf:params:oauth:token-type:id_token",
            "requested_token_type": "urn:shopify:params:oauth:token-type:offline-access-token",
            "expiring": "1",
        },
        timeout=15,
    )

    response.raise_for_status()
    return response.json()
