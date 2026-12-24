"""Alembic environment.

Reads DATABASE_URL from app settings (.env) so the same migrations work on
any machine without editing alembic.ini.
"""

from __future__ import annotations

from logging.config import fileConfig

from alembic import context
from sqlalchemy import engine_from_config, pool

from app.core.config import settings
from app.core.database import Base

# Import every model so Base.metadata is complete for autogenerate.
from app.models.credentils import Credentials  # noqa: F401
from app.models.store_agents.knowledge_base import KnowledgeBase  # noqa: F401
from app.models.store_agents.knowledge_base_document import (  # noqa: F401
    KnowledgeBaseDocument,
)
from app.models.store_agents.store_agent import StoreAgent  # noqa: F401
from app.models.stores.stores import Stores  # noqa: F401
# from app.models.widget_settings import WidgetSettings  # noqa: F401
from app.models.widgetSettings import WidgetSettings  # noqa: F401
config = context.config

if config.config_file_name is not None:
    try:
        fileConfig(config.config_file_name)
    except Exception:
        # Logging sections are optional.
        pass

config.set_main_option(
    "sqlalchemy.url",
    settings.DATABASE_URL.replace("%", "%%"),
)

target_metadata = Base.metadata


def run_migrations_offline() -> None:
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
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
