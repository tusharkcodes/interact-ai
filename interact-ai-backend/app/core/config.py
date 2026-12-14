from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Literal


class Settings(BaseSettings):
    DATABASE_URL: str
    SHOPIFY_CLIENT_ID: str
    SHOPIFY_CLIENT_SECRET: str
    INTERNAL_SYNC_SECRET: str
    RAG_RETRIEVAL_MODE: Literal["dense", "hybrid"] = "dense"
    RAG_CANDIDATE_LIMIT: int = 20

    # Local document uploads (swap for S3/R2 later).
    UPLOAD_DIR: str = "uploads"
    MAX_UPLOAD_BYTES: int = 10 * 1024 * 1024

    # Vector store
    QDRANT_URL: str = "http://localhost:6333"
    QDRANT_COLLECTION: str = "interact_knowledge_base_hybrid_v2"

    # Local embeddings (Ollama). Same model for upload and chat retrieval.
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLAMA_EMBED_TIMEOUT_SECONDS: int = 120
    # QDRANT_COLLECTION: str = "interact_knowledge_base"

    # Conversation short-buffer + summary cache
    REDIS_URL: str = "redis://localhost:6379/0"

    # Default LLM (Groq OpenAI-compatible API)
    GROQ_API_KEY: str = ""
    GROQ_BASE_URL: str = "https://api.groq.com/openai/v1"
    DEFAULT_LLM_PROVIDER: str = "groq"
    DEFAULT_LLM_MODEL: str = "Qwen/Qwen3.6-27B"

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
    )


settings = Settings()