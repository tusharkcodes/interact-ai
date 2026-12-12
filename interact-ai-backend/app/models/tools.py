
from datetime import datetime
from enum import Enum as PyEnum

from sqlalchemy import (
    Integer,
    String,
    DateTime,
    JSON,
    Enum,
    func
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class ToolStatus(PyEnum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    ABANDONED = "abonded"


class Tools(Base):
    __tablename__ = "tools"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True,
        autoincrement=True
    )

    tool_name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        unique=True
    )

    tool_config: Mapped[dict] = mapped_column(
        JSON,
        nullable=False
    )

    channels: Mapped[list[str]] = mapped_column(
        JSONB,
        nullable=False,
        default=list
    )

    status: Mapped[ToolStatus] = mapped_column(
        Enum(
            ToolStatus,
            name="tool_status",
            values_callable=lambda enum_cls: [e.value for e in enum_cls]
        ),
        nullable=False,
        default=ToolStatus.ACTIVE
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
