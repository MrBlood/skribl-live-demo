"""Quiet this post (the owner's "all yes" to Talking, mocked, Nov 28;
DECISIONS.md, "Quiet this post"; social/quiet.py).

On the site's own chain (social_alembic_version); nothing of Skribl's is read
or altered.

  social_quiet_posts             one row a person a post: that person no
                                 longer hears about it in Activity or as a
                                 nudge; unique per pair

NO DATA WORK: a new table, empty. The downgrade drops it.

Revision ID: e1b7c4d92a60
Revises: c9e2a7f41d08
Create Date: 2026-11-28
"""
from alembic import op
import sqlalchemy as sa

revision = "e1b7c4d92a60"
down_revision = "c9e2a7f41d08"
branch_labels = None
depends_on = None

BigId = sa.BigInteger().with_variant(sa.Integer(), "sqlite")


def upgrade():
    op.create_table(
        "social_quiet_posts",
        sa.Column("id", BigId, primary_key=True),
        sa.Column("person_id", BigId, sa.ForeignKey("social_people.id", ondelete="CASCADE"), nullable=False),
        sa.Column("post_id", BigId, sa.ForeignKey("social_posts.id", ondelete="CASCADE"), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_social_quiet_posts_person_post", "social_quiet_posts", ["person_id", "post_id"], unique=True)
    op.create_index("ix_social_quiet_posts_post_id", "social_quiet_posts", ["post_id"])


def downgrade():
    op.drop_index("ix_social_quiet_posts_post_id", table_name="social_quiet_posts")
    op.drop_index("ix_social_quiet_posts_person_post", table_name="social_quiet_posts")
    op.drop_table("social_quiet_posts")
