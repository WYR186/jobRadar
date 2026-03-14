"""Phase 2 input layer — add fields for content hash, dedup, ingestion method

Revision ID: 0002
Revises: 0001
Create Date: 2026-03-13

Changes:
- jobs: add apply_url, content_hash, ingestion_method, dedup_key
- job_raw_contents: add content_hash, ingestion_method, content_length
- resumes: add content_hash, file_size, mime_type
"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = "0002"
down_revision: Union[str, None] = "0001"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # jobs: add new columns
    op.add_column("jobs", sa.Column("apply_url", sa.Text, nullable=True))
    op.add_column("jobs", sa.Column("content_hash", sa.String(64), nullable=True))
    op.add_column("jobs", sa.Column("ingestion_method", sa.String(32), nullable=False, server_default="manual"))
    op.add_column("jobs", sa.Column("dedup_key", sa.String(256), nullable=True))
    op.create_index("ix_jobs_content_hash", "jobs", ["content_hash"])
    op.create_index("ix_jobs_dedup_key", "jobs", ["dedup_key"])

    # job_raw_contents: add new columns
    op.add_column("job_raw_contents", sa.Column("content_hash", sa.String(64), nullable=True))
    op.add_column("job_raw_contents", sa.Column("ingestion_method", sa.String(32), nullable=False, server_default="manual"))
    op.add_column("job_raw_contents", sa.Column("content_length", sa.Integer, nullable=True))

    # resumes: add new columns
    op.add_column("resumes", sa.Column("content_hash", sa.String(64), nullable=True))
    op.add_column("resumes", sa.Column("file_size", sa.Integer, nullable=True))
    op.add_column("resumes", sa.Column("mime_type", sa.String(64), nullable=True))


def downgrade() -> None:
    # resumes
    op.drop_column("resumes", "mime_type")
    op.drop_column("resumes", "file_size")
    op.drop_column("resumes", "content_hash")

    # job_raw_contents
    op.drop_column("job_raw_contents", "content_length")
    op.drop_column("job_raw_contents", "ingestion_method")
    op.drop_column("job_raw_contents", "content_hash")

    # jobs
    op.drop_index("ix_jobs_dedup_key", "jobs")
    op.drop_index("ix_jobs_content_hash", "jobs")
    op.drop_column("jobs", "dedup_key")
    op.drop_column("jobs", "ingestion_method")
    op.drop_column("jobs", "content_hash")
    op.drop_column("jobs", "apply_url")
