"""Phase 6 hardening — add pipeline_status and score_stale to jobs table

Revision ID: 0006
Revises: 0005
Create Date: 2026-03-13
"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = "0006"
down_revision: Union[str, None] = "0005"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Add pipeline_status column to jobs table
    # Values: imported | content_fetched | extracted | scored | notified
    op.add_column(
        "jobs",
        sa.Column(
            "pipeline_status",
            sa.String(32),
            nullable=True,
            server_default="imported",
        ),
    )

    # Add score_stale flag to jobs table
    op.add_column(
        "jobs",
        sa.Column(
            "score_stale",
            sa.Boolean,
            nullable=True,
            server_default=sa.false(),
        ),
    )

    # Index on pipeline_status for efficient filtering
    op.create_index("ix_jobs_pipeline_status", "jobs", ["pipeline_status"])


def downgrade() -> None:
    op.drop_index("ix_jobs_pipeline_status", "jobs")
    op.drop_column("jobs", "score_stale")
    op.drop_column("jobs", "pipeline_status")
