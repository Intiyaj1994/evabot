"""create holidays

Revision ID: 9e4b7f20c1a5
Revises: 7c2a91d4e6b3

"""
from typing import Sequence, Union

from alembic import op


# revision identifiers, used by Alembic.
revision: str = '9e4b7f20c1a5'
down_revision: Union[str, Sequence[str], None] = '7c2a91d4e6b3'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("""
        CREATE TABLE holidays (
          holiday_id   INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
          country_code TEXT NOT NULL,
          holiday_date DATE NOT NULL,
          name         TEXT NOT NULL,
          UNIQUE (country_code, holiday_date, name)
        )
    """)
    op.execute("""
        INSERT INTO holidays (country_code, holiday_date, name) VALUES
          ('IN', '2027-01-26', 'Republic Day'),
          ('IN', '2027-08-15', 'Independence Day'),
          ('IN', '2027-10-02', 'Gandhi Jayanti'),
          ('AE', '2027-01-01', 'New Year''s Day'),
          ('AE', '2027-12-02', 'National Day'),
          ('GB', '2027-01-01', 'New Year''s Day'),
          ('GB', '2027-03-26', 'Good Friday'),
          ('GB', '2027-05-03', 'Early May Bank Holiday'),
          ('SG', '2027-01-01', 'New Year''s Day'),
          ('SG', '2027-05-01', 'Labour Day'),
          ('SG', '2027-08-09', 'National Day')
    """)


def downgrade() -> None:
    op.execute("DROP TABLE holidays")
