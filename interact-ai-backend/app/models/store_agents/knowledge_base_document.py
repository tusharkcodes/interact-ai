import uuid

from sqlalchemy import (
    String,
    Text,
    BigInteger,
    Integer,
    DateTime,
    ForeignKey,
    Index,
    func,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class KnowledgeBaseDocument(Base):
    __tablename__ = "knowledge_base_documents"

    # Primary key
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    # Foreign key
    knowledge_base_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("knowledge_bases.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    # Tenant identification
    shop_id: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        index=True
    )

    # Document information
    name: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

    original_filename: Mapped[str] = mapped_column(
        String(512),
        nullable=False
    )

    file_extension: Mapped[str] = mapped_column(
        String(20),
        nullable=False
    )

    mime_type: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True
    )

    file_size_bytes: Mapped[int] = mapped_column(
        BigInteger,
        nullable=False
    )

    storage_path: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    # Processing information
    status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        default="pending",
        server_default="pending"
    )

    chunk_count: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True
    )

    error_message: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    # Timestamps
    created_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    updated_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )

    processed_at: Mapped[DateTime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    # Relationship
    knowledge_base = relationship(
        "KnowledgeBase",
        back_populates="documents"
    )

    # Composite indexes
    __table_args__ = (
        Index(
            "idx_kb_documents_shop_status",
            "shop_id",
            "status"
        ),
    )