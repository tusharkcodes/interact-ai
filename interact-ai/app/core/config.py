from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    DATABASE_URL: str
    SHOPIFY_CLIENT_ID: str
    SHOPIFY_CLIENT_SECRET: str
    INTERNAL_SYNC_SECRET: str

    # Local document uploads (swap for S3/R2 later).
    UPLOAD_DIR: str = "uploads"
    MAX_UPLOAD_BYTES: int = 10 * 1024 * 1024

    # Vector store
    QDRANT_URL: str = "http://localhost:6333"
    QDRANT_COLLECTION: str = "interact_knowledge_base"

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
    )


settings = Settings()