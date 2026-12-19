"""add storefront access token to stores

Revision ID: 20261220_0003
Revises: 20251128_0001
Create Date: 2026-12-20 03:14:00.000000

Adds a nullable Storefront API token used only by cart tools.
Existing Admin token columns are unchanged.
"""

from __future__ import annotations

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "20261220_0003"
down_revision: Union[str, Sequence[str], None] = "20251128_0001"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "stores",
        sa.Column("storefront_access_token", sa.Text(), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("stores", "storefront_access_token")
