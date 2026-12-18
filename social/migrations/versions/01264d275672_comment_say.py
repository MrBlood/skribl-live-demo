"""Her say, who can comment (B06: the owner's "Yes to all", Dec 18, to its
mock): on a post, as who can draw back on it and who can quote it.

On the site's own chain (social_alembic_version); nothing of Skribl's is read
or altered.

  social_posts.comment_by        "follow" or "nobody"; null is everyone
  social_people.new_comment_by   what a new post of theirs starts as (Settings'
                                 New posts start as); null is everyone

NO DATA WORK: every post from before is open to everyone, as it was.

The downgrade drops both columns. On SQLite that rebuilds social_people, so
the names' index on an expression is taken off first and put back after, as
the chain's other column drops do.

Revision ID: 01264d275672
Revises: de6f49b1c068
Create Date: 2026-12-18
"""
from alembic import op
import sqlalchemy as sa

revision = "01264d275672"
down_revision = "de6f49b1c068"
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table("social_posts") as b:
        b.add_column(sa.Column("comment_by", sa.String(8), nullable=True))
    with op.batch_alter_table("social_people") as b:
        b.add_column(sa.Column("new_comment_by", sa.String(8), nullable=True))


def downgrade():
    # Dropping a column rebuilds the table on SQLite, and the rebuild cannot
    # carry an index on an expression: the names' index (6dc6c4054756) is
    # taken off first and put back after, as it was (d4a9e7b31c08,
    # f3d8a6b20c15, de6f49b1c068).
    op.drop_index("ix_social_people_name_key", table_name="social_people")
    with op.batch_alter_table("social_people") as b:
        b.drop_column("new_comment_by")
    op.create_index("ix_social_people_name_key", "social_people", [sa.text("lower(display_name)")])
    with op.batch_alter_table("social_posts") as b:
        b.drop_column("comment_by")
