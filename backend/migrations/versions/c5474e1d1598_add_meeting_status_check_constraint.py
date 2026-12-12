"""add meeting status check constraint

Revision ID: c5474e1d1598
Revises: ed9fc979b186
Create Date: 2026-11-02 01:13:06.528459

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'c5474e1d1598'
down_revision: Union[str, Sequence[str], None] = 'ed9fc979b186'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

def upgrade() -> None:
    """Add a constraint to validate meeting statuses."""
    op.create_check_constraint(
        "ck_meetings_status_valid",
        "meetings",
        "status IN ('scheduled', 'in_progress', 'processing', 'review', 'completed', 'failed', 'cancelled')",
    )


def downgrade() -> None:
    """Remove the meeting status constraint."""
    op.drop_constraint(
        "ck_meetings_status_valid",
        "meetings",
        type_="check",
    )