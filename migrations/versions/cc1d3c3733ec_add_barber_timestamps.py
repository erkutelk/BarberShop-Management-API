"""add barber timestamps

Revision ID: cc1d3c3733ec
Revises: 79511365a7e9
Create Date: 2026-12-26 00:55:41.019092

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'cc1d3c3733ec'
down_revision: Union[str, Sequence[str], None] = '79511365a7e9'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None



def upgrade() -> None:
    op.add_column(
        'barbers',
        sa.Column(
            'created_at',
            sa.DateTime(timezone=True),
            server_default=sa.text('now()'),
            nullable=True
        )
    )

    op.add_column(
        'barbers',
        sa.Column(
            'updated_at',
            sa.DateTime(timezone=True),
            server_default=sa.text('now()'),
            nullable=True
        )
    )


def downgrade() -> None:
    op.drop_column('barbers', 'updated_at')
    op.drop_column('barbers', 'created_at')

    # ### end Alembic commands ###
