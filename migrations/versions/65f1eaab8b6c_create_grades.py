"""create grades

Revision ID: 65f1eaab8b6c
Revises: fe4d6fd79dbc

"""
from typing import Sequence, Union

from alembic import op


# revision identifiers, used by Alembic.
revision: str = '65f1eaab8b6c'
down_revision: Union[str, Sequence[str], None] = 'fe4d6fd79dbc'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("""
        CREATE TABLE grades (
          grade_id    TEXT PRIMARY KEY,
          grade_name  TEXT NOT NULL,
          grade_level INTEGER NOT NULL
        )
    """)


def downgrade() -> None:
    op.execute("DROP TABLE grades")
