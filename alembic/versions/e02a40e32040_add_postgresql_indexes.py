"""Add PostgreSQL indexes

Revision ID: e02a40e32040
Revises: 5c78709c60fa
Create Date: 2025-09-02 20:58:09.217034

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'e02a40e32040'
down_revision: Union[str, Sequence[str], None] = '5c78709c60fa'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    pass


def downgrade() -> None:
    """Downgrade schema."""
    pass
