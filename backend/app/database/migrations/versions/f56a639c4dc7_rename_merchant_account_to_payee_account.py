"""rename merchant account to payee account

Revision ID: f56a639c4dc7
Revises: 4e01f17ba17d
Create Date: 2026-12-29 17:07:22.652731

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'f56a639c4dc7'
down_revision: Union[str, Sequence[str], None] = '4e01f17ba17d'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def _rename(old: str, new: str) -> None:
    """Rename the column in place, keeping its data, index and foreign key."""
    op.alter_column("transactions", f"{old}_account_id", new_column_name=f"{new}_account_id")
    op.execute(f"ALTER INDEX ix_transactions_{old}_account_id RENAME TO ix_transactions_{new}_account_id")
    op.execute(
        f"ALTER TABLE transactions RENAME CONSTRAINT transactions_{old}_account_id_fkey "
        f"TO transactions_{new}_account_id_fkey"
    )


def upgrade() -> None:
    """Upgrade schema."""
    _rename("merchant", "payee")


def downgrade() -> None:
    """Downgrade schema."""
    _rename("payee", "merchant")
