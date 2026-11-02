from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.models.stores.stores import Stores
from app.core.database import get_db
from app.core.shopify_auth import get_shop_from_id_token

router = APIRouter()


@router.get("/dashboard")
def get_dashboard(shop: str = Depends(get_shop_from_id_token)):
    return {
        "shop": shop.shop_domain,
        "total_users": 100,
        "active_users": 80,
        "inactive_users": 20,
    }



@router.get("/dashboard/users")
def get_dashboard_users(shop: str = Depends(get_shop_from_id_token), db: Session = Depends(get_db)):
    total_users = db.query(Stores).count()

    active_users = db.query(Stores).filter(
        Stores.installation_status == "installed"
    ).count()

    inactive_users = db.query(Stores).filter(
        Stores.installation_status == "uninstalled"
    ).count()

    return {
        "total_users": total_users,
        "active_users": active_users,
        "inactive_users": inactive_users,
    }
