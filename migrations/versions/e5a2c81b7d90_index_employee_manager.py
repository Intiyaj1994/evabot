"""index employee manager

Revision ID: e5a2c81b7d90
Revises: d7f019c3a8b5

"""
from typing import Sequence, Union

from alembic import op


# revision identifiers, used by Alembic.
revision: str = 'e5a2c81b7d90'
down_revision: Union[str, Sequence[str], None] = 'd7f019c3a8b5'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute(
        "CREATE INDEX employees_manager_employee_id_idx ON employees (manager_employee_id)"
    )


def downgrade() -> None:
    op.execute("DROP INDEX employees_manager_employee_id_idx")
