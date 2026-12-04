"""phone number adding for our users table

Revision ID: 81c1249ae5de
Revises: 
Create Date: 2026-12-04 16:14:50.462485

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '81c1249ae5de'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


# Eikhane amra DataBase Add korar kaj koreteci
def upgrade() -> None:
    """Upgrade schema."""
    #pass
    op.add_column('users',sa.Column('phone_number',sa.String(20),nullable = True))


def downgrade() -> None:
    """Downgrade schema."""
    #pass
    op.drop_column('users','phone_number')
