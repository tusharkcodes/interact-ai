from fastapi import FastAPI
# from app.routes.dashboard.dashboard_route import router as dashboard_router
from app.routers.dashboard.dashboard_route import router as dashboard_router
from app.routers.auth import router as auth_router
from app.routers.shopifyInit import router as shopify_init_router
from app.core.config import settings

print(f"Database URL: {settings.DATABASE_URL}")

app = FastAPI()

app.include_router(dashboard_router, prefix="/api/shop", tags=["dashboard"])
app.include_router(auth_router, prefix="/api/auth", tags=["Authentication"])
app.include_router(shopify_init_router, prefix="/api/internal", tags=["Internal"])


@app.get("/")
def read_root():

    return {
       "message": "Welcome to the Interact AI API."
    }