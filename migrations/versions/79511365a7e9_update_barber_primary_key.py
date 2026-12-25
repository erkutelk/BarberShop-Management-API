"""update barber primary key

Revision ID: 79511365a7e9
Revises: c8f5e7423b42
Create Date: 2026-12-26 00:21:41.897433

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '79511365a7e9'
down_revision: Union[str, Sequence[str], None] = 'c8f5e7423b42'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None



def upgrade() -> None:
    op.alter_column(
        'barbers',
        'phone',
        existing_type=sa.VARCHAR(length=11),
        nullable=False
    )


def downgrade() -> None:
    op.alter_column(
        'barbers',
        'phone',
        existing_type=sa.VARCHAR(length=11),
        nullable=True
    )

