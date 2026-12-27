"""add employee links

Revision ID: 7c2a91d4e6b3
Revises: 65f1eaab8b6c

"""
from typing import Sequence, Union

from alembic import op


# revision identifiers, used by Alembic.
revision: str = '7c2a91d4e6b3'
down_revision: Union[str, Sequence[str], None] = '65f1eaab8b6c'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("""
        ALTER TABLE employees
          ADD COLUMN gender TEXT,
          ADD COLUMN grade_id TEXT REFERENCES grades(grade_id),
          ADD COLUMN location_id TEXT REFERENCES locations(location_id),
          ADD COLUMN manager_employee_id TEXT REFERENCES employees(employee_id)
    """)


def downgrade() -> None:
    op.execute("""
        ALTER TABLE employees
          DROP COLUMN manager_employee_id,
          DROP COLUMN location_id,
          DROP COLUMN grade_id,
          DROP COLUMN gender
    """)
