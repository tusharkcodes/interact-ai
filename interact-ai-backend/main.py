from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.routers.dashboard.dashboard_route import router as dashboard_router
from app.routers.auth import router as auth_router
from app.routers.shopifyInit import router as shopify_init_router
from app.routers.documents.documents import router as documents_router
from app.routers.chat import router as playground_chat_router
from app.routers.storefront_chat import router as storefront_chat_router
from app.routers.agents.agent_route import router as agent_router
from app.routers.customization.customization_route import router as customization_router
from app.core.config import settings
from app.core.qdrant_client import create_collection

print(f"Database URL: {settings.DATABASE_URL}")

@asynccontextmanager
async def lifespan(app: FastAPI):
    create_collection()
    yield

app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(dashboard_router, prefix="/api/shop", tags=["Dashboard"])
app.include_router(auth_router, prefix="/api/auth", tags=["Authentication"])
app.include_router(documents_router, prefix="/api/documents", tags=["Documents"])
app.include_router(agent_router, prefix="/api/agent", tags=["Agents"])
app.include_router(shopify_init_router, prefix="/api/internal", tags=["Internal"])
app.include_router(storefront_chat_router, prefix="/api/internal", tags=["Storefront"])
app.include_router(playground_chat_router, prefix="/api/chat", tags=["Chat"])
app.include_router(customization_router, prefix="/api/widget", tags=["Customization"])


@app.get("/")
def read_root():
    return {
       "message": "Welcome to the Interact AI API."
    }