
from datetime import datetime

from sqlalchemy import (
    Integer,
    String,
    DateTime,
    JSON,
    func
)
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class WidgetSettings(Base):
    __tablename__ = "widget_settings"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True,
        autoincrement=True
    )

    store_id: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
        index=True
    )

    channel: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        default="shopify"
    )

    configs: Mapped[dict] = mapped_column(
        JSON,
        nullable=False,
        default=dict
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )
