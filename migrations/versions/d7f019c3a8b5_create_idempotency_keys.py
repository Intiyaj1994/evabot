"""create idempotency keys

Revision ID: d7f019c3a8b5
Revises: b3d85a6f1e42

"""
from typing import Sequence, Union

from alembic import op


# revision identifiers, used by Alembic.
revision: str = 'd7f019c3a8b5'
down_revision: Union[str, Sequence[str], None] = 'b3d85a6f1e42'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("""
        CREATE TABLE idempotency_keys (
          idempotency_key TEXT PRIMARY KEY,
          request_hash    TEXT NOT NULL,
          policy_id       INTEGER REFERENCES policies(policy_id) ON DELETE CASCADE,
          created_at      TIMESTAMPTZ NOT NULL DEFAULT now()
        )
    """)


def downgrade() -> None:
    op.execute("DROP TABLE idempotency_keys")
