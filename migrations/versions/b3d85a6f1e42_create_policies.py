"""create policies

Revision ID: b3d85a6f1e42
Revises: 9e4b7f20c1a5

"""
from typing import Sequence, Union

from alembic import op


# revision identifiers, used by Alembic.
revision: str = 'b3d85a6f1e42'
down_revision: Union[str, Sequence[str], None] = '9e4b7f20c1a5'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("""
        CREATE TABLE policies (
          policy_id      INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
          policy_code    TEXT NOT NULL,
          version        INTEGER NOT NULL CHECK (version > 0),
          title          TEXT NOT NULL,
          body           TEXT NOT NULL,
          country_code   TEXT,
          effective_from DATE NOT NULL,
          UNIQUE (policy_code, version)
        )
    """)
    op.execute("""
        INSERT INTO policies
          (policy_code, version, title, body, country_code, effective_from)
        VALUES
          ('LEAVE', 1, 'Annual Leave', 'Employees get 18 days of leave a year.', NULL, '2025-01-01'),
          ('LEAVE', 2, 'Annual Leave', 'Employees get 20 days of leave a year.', NULL, '2026-01-01'),
          ('REMOTE', 1, 'Remote Work', 'Employees may work remotely 2 days a week.', NULL, '2025-06-01'),
          ('CONDUCT', 1, 'Code of Conduct', 'Treat every colleague with respect.', NULL, '2025-01-01'),
          ('NOTICE-IN', 1, 'Notice Period India', 'The notice period is 60 days.', 'IN', '2025-01-01'),
          ('TRAVEL-AE', 1, 'Travel Allowance UAE', 'A monthly travel allowance is paid.', 'AE', '2025-01-01')
    """)


def downgrade() -> None:
    op.execute("DROP TABLE policies")
