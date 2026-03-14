"""Initial schema

Revision ID: 0001
Revises:
Create Date: 2026-03-13

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = "0001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "companies",
        sa.Column("id", sa.String(64), primary_key=True),
        sa.Column("name", sa.String(256), nullable=False),
        sa.Column("domain", sa.String(256)),
        sa.Column("known_sponsor", sa.Boolean),
        sa.Column("sponsor_notes", sa.Text),
        sa.Column("created_at", sa.DateTime, nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime, nullable=False, server_default=sa.func.now()),
    )
    op.create_index("ix_companies_name", "companies", ["name"])

    op.create_table(
        "jobs",
        sa.Column("id", sa.String(64), primary_key=True),
        sa.Column("source", sa.String(64), nullable=False),
        sa.Column("source_url", sa.Text),
        sa.Column("source_job_id", sa.String(256)),
        sa.Column("schema_version", sa.String(16), nullable=False, server_default="1.0"),
        sa.Column("title", sa.String(512), nullable=False),
        sa.Column("company_id", sa.String(64), sa.ForeignKey("companies.id")),
        sa.Column("company_name", sa.String(256), nullable=False),
        sa.Column("location", sa.String(256)),
        sa.Column("remote", sa.Boolean),
        sa.Column("job_type", sa.String(32), server_default="unknown"),
        sa.Column("level", sa.String(32), server_default="unknown"),
        sa.Column("sponsorship_status", sa.String(32), server_default="unknown"),
        sa.Column("sponsorship_notes", sa.Text),
        sa.Column("us_work_auth_required", sa.Boolean),
        sa.Column("tech_stack", sa.JSON, server_default="[]"),
        sa.Column("domains", sa.JSON, server_default="[]"),
        sa.Column("posted_at", sa.DateTime),
        sa.Column("expires_at", sa.DateTime),
        sa.Column("created_at", sa.DateTime, nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime, nullable=False, server_default=sa.func.now()),
    )

    op.create_table(
        "job_raw_contents",
        sa.Column("id", sa.String(64), primary_key=True),
        sa.Column("job_id", sa.String(64), sa.ForeignKey("jobs.id"), nullable=False, unique=True),
        sa.Column("raw_html", sa.Text),
        sa.Column("raw_text", sa.Text),
        sa.Column("fetched_at", sa.DateTime, nullable=False, server_default=sa.func.now()),
    )

    op.create_table(
        "job_extractions",
        sa.Column("id", sa.String(64), primary_key=True),
        sa.Column("job_id", sa.String(64), sa.ForeignKey("jobs.id"), nullable=False, unique=True),
        sa.Column("schema_version", sa.String(16), server_default="1.0"),
        sa.Column("extractor_version", sa.String(32), server_default="0.1"),
        sa.Column("sponsorship_status", sa.String(32), server_default="unknown"),
        sa.Column("sponsorship_confidence", sa.Float, server_default="0.0"),
        sa.Column("sponsorship_notes", sa.Text),
        sa.Column("tech_stack", sa.JSON, server_default="[]"),
        sa.Column("domains", sa.JSON, server_default="[]"),
        sa.Column("required_skills", sa.JSON, server_default="[]"),
        sa.Column("preferred_skills", sa.JSON, server_default="[]"),
        sa.Column("min_experience_years", sa.Integer),
        sa.Column("extraction_method", sa.String(32), server_default="rule_based"),
        sa.Column("raw_signals", sa.JSON, server_default="{}"),
        sa.Column("extracted_at", sa.DateTime, nullable=False, server_default=sa.func.now()),
    )

    op.create_table(
        "resumes",
        sa.Column("id", sa.String(64), primary_key=True),
        sa.Column("user_id", sa.String(64), nullable=False, server_default="default"),
        sa.Column("variant", sa.String(64), nullable=False),
        sa.Column("filename", sa.String(512)),
        sa.Column("file_path", sa.Text),
        sa.Column("raw_text", sa.Text),
        sa.Column("is_active", sa.Boolean, server_default="true"),
        sa.Column("created_at", sa.DateTime, nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime, nullable=False, server_default=sa.func.now()),
    )

    op.create_table(
        "resume_features",
        sa.Column("id", sa.String(64), primary_key=True),
        sa.Column("resume_id", sa.String(64), sa.ForeignKey("resumes.id"), nullable=False, unique=True),
        sa.Column("schema_version", sa.String(16), server_default="1.0"),
        sa.Column("feature_version", sa.String(32), server_default="0.1"),
        sa.Column("skills", sa.JSON, server_default="[]"),
        sa.Column("languages", sa.JSON, server_default="[]"),
        sa.Column("frameworks", sa.JSON, server_default="[]"),
        sa.Column("domains", sa.JSON, server_default="[]"),
        sa.Column("total_experience_years", sa.Float),
        sa.Column("education_level", sa.String(64)),
        sa.Column("gpa", sa.Float),
        sa.Column("university", sa.String(256)),
        sa.Column("major", sa.String(256)),
        sa.Column("extracted_at", sa.DateTime, nullable=False, server_default=sa.func.now()),
    )

    op.create_table(
        "job_scores",
        sa.Column("id", sa.String(64), primary_key=True),
        sa.Column("job_id", sa.String(64), sa.ForeignKey("jobs.id"), nullable=False),
        sa.Column("resume_id", sa.String(64), sa.ForeignKey("resumes.id")),
        sa.Column("schema_version", sa.String(16), server_default="1.0"),
        sa.Column("scoring_version", sa.String(32), server_default="0.1"),
        sa.Column("total_score", sa.Float, nullable=False),
        sa.Column("sponsorship_score", sa.Float, server_default="0.0"),
        sa.Column("skill_match_score", sa.Float, server_default="0.0"),
        sa.Column("domain_match_score", sa.Float, server_default="0.0"),
        sa.Column("level_match_score", sa.Float, server_default="0.0"),
        sa.Column("recency_score", sa.Float, server_default="0.0"),
        sa.Column("recommended_resume_id", sa.String(64)),
        sa.Column("recommended_resume_variant", sa.String(64)),
        sa.Column("worth_applying", sa.Boolean, server_default="false"),
        sa.Column("priority", sa.String(16), server_default="normal"),
        sa.Column("breakdown_json", sa.JSON, server_default="{}"),
        sa.Column("scored_at", sa.DateTime, nullable=False, server_default=sa.func.now()),
    )

    op.create_table(
        "notifications",
        sa.Column("id", sa.String(64), primary_key=True),
        sa.Column("job_id", sa.String(64), sa.ForeignKey("jobs.id"), nullable=False),
        sa.Column("channel", sa.String(32), nullable=False),
        sa.Column("schema_version", sa.String(16), server_default="1.0"),
        sa.Column("title", sa.String(512)),
        sa.Column("company", sa.String(256)),
        sa.Column("job_url", sa.Text),
        sa.Column("sponsorship_status", sa.String(32)),
        sa.Column("total_score", sa.Float),
        sa.Column("recommended_resume", sa.String(64)),
        sa.Column("key_reasons", sa.JSON, server_default="[]"),
        sa.Column("sent_at", sa.DateTime),
        sa.Column("created_at", sa.DateTime, nullable=False, server_default=sa.func.now()),
    )

    op.create_table(
        "user_preferences",
        sa.Column("id", sa.String(64), primary_key=True),
        sa.Column("user_id", sa.String(64), nullable=False, unique=True),
        sa.Column("schema_version", sa.String(16), server_default="1.0"),
        sa.Column("require_sponsorship", sa.Boolean, server_default="true"),
        sa.Column("visa_status", sa.String(32), server_default="F1-OPT"),
        sa.Column("target_job_types", sa.JSON, server_default='["intern","new_grad"]'),
        sa.Column("target_domains", sa.JSON, server_default='["swe","ml","data","systems"]'),
        sa.Column("target_locations", sa.JSON, server_default="[]"),
        sa.Column("remote_ok", sa.Boolean, server_default="true"),
        sa.Column("min_score_threshold", sa.Float, server_default="0.4"),
        sa.Column("blocked_companies", sa.JSON, server_default="[]"),
        sa.Column("blocked_keywords", sa.JSON, server_default="[]"),
        sa.Column("notification_channels", sa.JSON, server_default='["console"]'),
        sa.Column("notify_above_score", sa.Float, server_default="0.6"),
        sa.Column("updated_at", sa.DateTime, nullable=False, server_default=sa.func.now()),
    )

    op.create_table(
        "feedback_events",
        sa.Column("id", sa.String(64), primary_key=True),
        sa.Column("job_id", sa.String(64), nullable=False),
        sa.Column("user_id", sa.String(64), nullable=False, server_default="default"),
        sa.Column("schema_version", sa.String(16), server_default="1.0"),
        sa.Column("action", sa.String(32), nullable=False),
        sa.Column("resume_used", sa.String(64)),
        sa.Column("notes", sa.Text),
        sa.Column("created_at", sa.DateTime, nullable=False, server_default=sa.func.now()),
    )


def downgrade() -> None:
    op.drop_table("feedback_events")
    op.drop_table("user_preferences")
    op.drop_table("notifications")
    op.drop_table("job_scores")
    op.drop_table("resume_features")
    op.drop_table("resumes")
    op.drop_table("job_extractions")
    op.drop_table("job_raw_contents")
    op.drop_table("jobs")
    op.drop_index("ix_companies_name", "companies")
    op.drop_table("companies")
