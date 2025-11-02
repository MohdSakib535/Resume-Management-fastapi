"""add search logs table

Revision ID: 3b8f2a4d9abc
Revises: 1950c7d2c043
Create Date: 2025-03-02 10:30:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '3b8f2a4d9abc'
down_revision: Union[str, None] = '1950c7d2c043'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        'search_logs',
        sa.Column('id', sa.Integer(), primary_key=True, nullable=False),
        sa.Column('query', sa.String(length=255), nullable=False),
        sa.Column('results_count', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('took_ms', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
    )
    op.create_index(op.f('ix_search_logs_id'), 'search_logs', ['id'], unique=False)


def downgrade() -> None:
    op.drop_index(op.f('ix_search_logs_id'), table_name='search_logs')
    op.drop_table('search_logs')

