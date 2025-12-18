"""create videos and video_snapshots

Revision ID: 421dddfa5789
Revises: 
Create Date: 2025-12-18 21:08:31.878518

"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = '421dddfa5789'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "videos",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("creator_id", sa.Uuid(), nullable=False),
        sa.Column("video_created_at", sa.TIMESTAMP(timezone=True), nullable=False),

        sa.Column("views_count", sa.Integer(), nullable=False),
        sa.Column("likes_count", sa.Integer(), nullable=False),
        sa.Column("comments_count", sa.Integer(), nullable=False),
        sa.Column("reports_count", sa.Integer(), nullable=False),

        sa.Column("created_at", sa.TIMESTAMP(timezone=True), nullable=False),
        sa.Column("updated_at", sa.TIMESTAMP(timezone=True), nullable=False),
    )

    op.create_table(
        "video_snapshots",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column(
            "video_id",
            sa.Uuid(),
            sa.ForeignKey("videos.id", ondelete="CASCADE"),
            nullable=False,
        ),

        sa.Column("views_count", sa.Integer(), nullable=False),
        sa.Column("likes_count", sa.Integer(), nullable=False),
        sa.Column("comments_count", sa.Integer(), nullable=False),
        sa.Column("reports_count", sa.Integer(), nullable=False),

        sa.Column("delta_views_count", sa.Integer(), nullable=False),
        sa.Column("delta_likes_count", sa.Integer(), nullable=False),
        sa.Column("delta_comments_count", sa.Integer(), nullable=False),
        sa.Column("delta_reports_count", sa.Integer(), nullable=False),

        sa.Column("created_at", sa.TIMESTAMP(timezone=True), nullable=False),
        sa.Column("updated_at", sa.TIMESTAMP(timezone=True), nullable=False),
    )

    op.create_index(
        "ix_video_snapshots_created_at",
        "video_snapshots",
        ["created_at"],
    )

    op.create_index(
        "ix_video_snapshots_video_id",
        "video_snapshots",
        ["video_id"],
    )
    pass


def downgrade() -> None:
    op.drop_index("ix_video_snapshots_video_id", table_name="video_snapshots")
    op.drop_index("ix_video_snapshots_created_at", table_name="video_snapshots")

    op.drop_table("video_snapshots")
    op.drop_table("videos")
    pass
