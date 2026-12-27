"""create locations

Revision ID: fe4d6fd79dbc
Revises:
Create Date: 2026-12-22 10:56:11.794693

"""
from typing import Sequence, Union

from alembic import op


# revision identifiers, used by Alembic.
revision: str = 'fe4d6fd79dbc'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("""
        CREATE TABLE locations (
          location_id  TEXT PRIMARY KEY,
          city         TEXT NOT NULL,
          country_code TEXT NOT NULL,
          country_name TEXT NOT NULL
        )
    """)


def downgrade() -> None:
    op.execute("DROP TABLE locations")
