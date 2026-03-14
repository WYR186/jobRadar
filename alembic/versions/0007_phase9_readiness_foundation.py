"""Phase 9 readiness foundation — ownership scope columns

Revision ID: 0007
Revises: 0006
Create Date: 2026-03-13
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0007"
down_revision: Union[str, None] = "0006"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "jobs",
        sa.Column("owner_user_id", sa.String(length=64), nullable=False, server_default="default"),
    )
    op.create_index("ix_jobs_owner_user_id", "jobs", ["owner_user_id"])

    op.add_column(
        "job_scores",
        sa.Column("user_id", sa.String(length=64), nullable=False, server_default="default"),
    )
    op.create_index("ix_job_scores_user_id", "job_scores", ["user_id"])

    op.add_column(
        "notifications",
        sa.Column("user_id", sa.String(length=64), nullable=False, server_default="default"),
    )
    op.create_index("ix_notifications_user_id", "notifications", ["user_id"])

    op.add_column(
        "digests",
        sa.Column("user_id", sa.String(length=64), nullable=False, server_default="default"),
    )
    op.create_index("ix_digests_user_id", "digests", ["user_id"])


def downgrade() -> None:
    op.drop_index("ix_digests_user_id", "digests")
    op.drop_column("digests", "user_id")

    op.drop_index("ix_notifications_user_id", "notifications")
    op.drop_column("notifications", "user_id")

    op.drop_index("ix_job_scores_user_id", "job_scores")
    op.drop_column("job_scores", "user_id")

    op.drop_index("ix_jobs_owner_user_id", "jobs")
    op.drop_column("jobs", "owner_user_id")
