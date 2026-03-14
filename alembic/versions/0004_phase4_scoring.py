"""Phase 4 scoring — add classification and explanation fields to job_scores

Revision ID: 0004
Revises: 0003
Create Date: 2026-03-13
"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = "0004"
down_revision: Union[str, None] = "0003"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("job_scores", sa.Column("classification_label", sa.String(32), nullable=True))
    op.add_column("job_scores", sa.Column("eligibility_score", sa.Float, nullable=True))
    op.add_column("job_scores", sa.Column("tech_fit_score", sa.Float, nullable=True))
    op.add_column("job_scores", sa.Column("project_relevance_score", sa.Float, nullable=True))
    op.add_column("job_scores", sa.Column("risk_penalty", sa.Float, nullable=True))
    op.add_column("job_scores", sa.Column("resume_route_scores", sa.JSON, nullable=True))
    op.add_column("job_scores", sa.Column("explanation_json", sa.JSON, nullable=True))
    op.add_column("job_scores", sa.Column("classifier_version", sa.String(32), nullable=True))
    op.create_index("ix_job_scores_classification", "job_scores", ["classification_label"])


def downgrade() -> None:
    op.drop_index("ix_job_scores_classification", "job_scores")
    op.drop_column("job_scores", "classifier_version")
    op.drop_column("job_scores", "explanation_json")
    op.drop_column("job_scores", "resume_route_scores")
    op.drop_column("job_scores", "risk_penalty")
    op.drop_column("job_scores", "project_relevance_score")
    op.drop_column("job_scores", "tech_fit_score")
    op.drop_column("job_scores", "eligibility_score")
    op.drop_column("job_scores", "classification_label")
