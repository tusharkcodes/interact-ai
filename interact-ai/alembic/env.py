

from alembic import context
from sqlalchemy import engine_from_config, pool

from app.core.config import settings
from app.core.database import Base

# Import models so SQLAlchemy registers their tables.
from app.models.stores.stores import Stores  # noqa: F401
from app.models.store_agents.knowledge_base import KnowledgeBase  # noqa: F401
from app.models.store_agents.knowledge_base_document import (  # noqa: F401
    KnowledgeBaseDocument,
)
from app.models.store_agents.store_agent import StoreAgent  # noqa: F401

config = context.config

# Skip fileConfig because alembic.ini has no logging sections.
# Logging configuration is optional for running migrations.
# Use the application's database URL.
config.set_main_option(
    "sqlalchemy.url",
    settings.DATABASE_URL.replace("%", "%%"),
)

# Alembic compares this metadata with the database schema.
target_metadata = Base.metadata


def run_migrations_offline() -> None:
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True,
        )

        with context.begin_transaction():
            context.run_migrations()

    connectable.dispose()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
