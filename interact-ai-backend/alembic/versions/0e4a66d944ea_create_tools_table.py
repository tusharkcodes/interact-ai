"""create tools table

Revision ID: 0e4a66d944ea
Revises: d6597f0b31c7
Create Date: 2026-12-24 03:51:58.281541

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '0e4a66d944ea'
down_revision: Union[str, Sequence[str], None] = 'd6597f0b31c7'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

from sqlalchemy.dialects import postgresql

def upgrade() -> None:
    tool_status = postgresql.ENUM(
        "active",
        "inactive",
        "abonded",
        name="tool_status",
        create_type=False,
    )
    tool_status.create(op.get_bind(), checkfirst=True)

    op.create_table(
        "tools",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("tool_name", sa.String(length=255), nullable=False),
        sa.Column("tool_config", sa.JSON(), nullable=False),
        sa.Column("channels", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("status", tool_status, nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("tool_name"),
    )
    op.create_index(op.f("ix_tools_id"), "tools", ["id"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_tools_id"), table_name="tools")
    op.drop_table("tools")
    postgresql.ENUM(name="tool_status").drop(op.get_bind(), checkfirst=True)