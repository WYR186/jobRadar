"""Phase 5 notifications — expand notifications + feedback + add digests table

Revision ID: 0005
Revises: 0004
Create Date: 2026-03-13
"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = "0005"
down_revision: Union[str, None] = "0004"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Expand notifications table
    op.add_column("notifications", sa.Column("mode", sa.String(32), nullable=True, server_default="realtime"))
    op.add_column("notifications", sa.Column("state", sa.String(32), nullable=True, server_default="sent"))
    op.add_column("notifications", sa.Column("dedup_key", sa.String(64), nullable=True))
    op.add_column("notifications", sa.Column("payload_json", sa.JSON, nullable=True))
    op.add_column("notifications", sa.Column("score_snapshot", sa.JSON, nullable=True))
    op.create_index("ix_notifications_dedup_key", "notifications", ["dedup_key"])
    op.create_index("ix_notifications_state", "notifications", ["state"])

    # New digests table
    op.create_table(
        "digests",
        sa.Column("id", sa.String(64), primary_key=True),
        sa.Column("period_start", sa.DateTime, nullable=False),
        sa.Column("period_end", sa.DateTime, nullable=False),
        sa.Column("generated_at", sa.DateTime, nullable=False, server_default=sa.func.now()),
        sa.Column("total_jobs", sa.Integer, server_default="0"),
        sa.Column("qualified_count", sa.Integer, server_default="0"),
        sa.Column("stretch_count", sa.Integer, server_default="0"),
        sa.Column("low_chance_count", sa.Integer, server_default="0"),
        sa.Column("blocked_count", sa.Integer, server_default="0"),
        sa.Column("channels", sa.JSON, server_default='["console"]'),
        sa.Column("payload_json", sa.JSON),
    )

    # Expand feedback_events table
    op.add_column("feedback_events", sa.Column("stage", sa.String(64), nullable=True))
    op.add_column("feedback_events", sa.Column("score_snapshot", sa.Float, nullable=True))
    op.add_column("feedback_events", sa.Column("classification_snapshot", sa.String(32), nullable=True))
    op.add_column("feedback_events", sa.Column("metadata_json", sa.JSON, nullable=True))


def downgrade() -> None:
    op.drop_column("feedback_events", "metadata_json")
    op.drop_column("feedback_events", "classification_snapshot")
    op.drop_column("feedback_events", "score_snapshot")
    op.drop_column("feedback_events", "stage")

    op.drop_table("digests")

    op.drop_index("ix_notifications_state", "notifications")
    op.drop_index("ix_notifications_dedup_key", "notifications")
    op.drop_column("notifications", "score_snapshot")
    op.drop_column("notifications", "payload_json")
    op.drop_column("notifications", "dedup_key")
    op.drop_column("notifications", "state")
    op.drop_column("notifications", "mode")
