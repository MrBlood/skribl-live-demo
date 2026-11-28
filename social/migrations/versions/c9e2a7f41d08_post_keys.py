"""A post's own key, made on the phone (the Bluesky diagnostic, Nov 28;
DECISIONS.md, "A retry posts once"; social/posts.py post_new).

On the site's own chain (social_alembic_version); nothing of Skribl's is read
or altered.

  social_posts
    client_key                   the composer's own name for a post, sent
                                 with it, so a Post pressed again after an
                                 answer that never came back finds the post
                                 it made instead of making a second; none on
                                 every post made before
    ix_social_posts_person_client_key
                                 one person's keys are unique (none never
                                 matches: NULLs are distinct in a unique
                                 index on SQLite and PostgreSQL alike)

NO DATA WORK: every post made before has no key, and is never matched.

The downgrade drops the index and the column.

Revision ID: c9e2a7f41d08
Revises: d3a8f1c6e2b4
Create Date: 2026-11-28
"""
from alembic import op
import sqlalchemy as sa

revision = "c9e2a7f41d08"
down_revision = "d3a8f1c6e2b4"
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table("social_posts") as b:
        b.add_column(sa.Column("client_key", sa.String(40), nullable=True))
    op.create_index("ix_social_posts_person_client_key", "social_posts", ["person_id", "client_key"], unique=True)


def downgrade():
    op.drop_index("ix_social_posts_person_client_key", table_name="social_posts")
    with op.batch_alter_table("social_posts") as b:
        b.drop_column("client_key")
