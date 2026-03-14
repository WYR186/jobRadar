"""Phase 3 extraction — add intelligence fields to job_extractions

Revision ID: 0003
Revises: 0002
Create Date: 2026-03-13

Changes:
- job_extractions: add summary, job_family, red_flags, realism_notes,
                       work_auth_signals, evidence_spans, signal_types,
                       prompt_version, pipeline_version
"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = "0003"
down_revision: Union[str, None] = "0002"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("job_extractions", sa.Column("summary", sa.Text, nullable=True))
    op.add_column("job_extractions", sa.Column("job_family", sa.String(32), nullable=True))
    op.add_column("job_extractions", sa.Column("red_flags", sa.JSON, nullable=True))
    op.add_column("job_extractions", sa.Column("realism_notes", sa.JSON, nullable=True))
    op.add_column("job_extractions", sa.Column("work_auth_signals", sa.JSON, nullable=True))
    op.add_column("job_extractions", sa.Column("evidence_spans", sa.JSON, nullable=True))
    op.add_column("job_extractions", sa.Column("signal_types", sa.JSON, nullable=True))
    op.add_column("job_extractions", sa.Column("prompt_version", sa.String(32), nullable=True))
    op.add_column("job_extractions", sa.Column("pipeline_version", sa.String(32), nullable=True, server_default="3.0"))


def downgrade() -> None:
    op.drop_column("job_extractions", "pipeline_version")
    op.drop_column("job_extractions", "prompt_version")
    op.drop_column("job_extractions", "signal_types")
    op.drop_column("job_extractions", "evidence_spans")
    op.drop_column("job_extractions", "work_auth_signals")
    op.drop_column("job_extractions", "realism_notes")
    op.drop_column("job_extractions", "red_flags")
    op.drop_column("job_extractions", "job_family")
    op.drop_column("job_extractions", "summary")
