"""create widget_settings table

Revision ID: d6597f0b31c7
Revises: 20261220_0003
Create Date: 2026-12-24 03:49:53.139225

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'd6597f0b31c7'
down_revision: Union[str, Sequence[str], None] = '20261220_0003'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        "widget_settings",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("store_id", sa.Integer(), nullable=True),
        sa.Column("channel", sa.String(length=100), nullable=False),
        sa.Column("configs", sa.JSON(), nullable=False),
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
    )
    op.create_index(
        op.f("ix_widget_settings_id"),
        "widget_settings",
        ["id"],
        unique=False,
    )
    op.create_index(
        op.f("ix_widget_settings_store_id"),
        "widget_settings",
        ["store_id"],
        unique=False,
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index(
        op.f("ix_widget_settings_store_id"),
        table_name="widget_settings",
    )
    op.drop_index(
        op.f("ix_widget_settings_id"),
        table_name="widget_settings",
    )
    op.drop_table("widget_settings")