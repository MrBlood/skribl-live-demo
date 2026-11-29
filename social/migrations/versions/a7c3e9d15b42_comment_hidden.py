"""A comment hidden by the one it is on (the owner's "all yes" to Talking,
mocked, Nov 28; DECISIONS.md, "Hide a comment"; social/comments.py _shown).

On the site's own chain (social_alembic_version); nothing of Skribl's is read
or altered.

  social_comments
    owner_hidden_at    when the post's or the drawing's owner hid it (draw-
                       backs' eye, for a comment): out of their post's list
                       and count for everybody but the two of them

NO DATA WORK: every comment is shown, as it was. The downgrade drops the
column: every comment hidden meanwhile is shown again.

Revision ID: a7c3e9d15b42
Revises: f3d8a6b20c15
Create Date: 2026-11-28
"""
from alembic import op
import sqlalchemy as sa

revision = "a7c3e9d15b42"
down_revision = "f3d8a6b20c15"
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table("social_comments") as t:
        t.add_column(sa.Column("owner_hidden_at", sa.DateTime(timezone=True), nullable=True))


def downgrade():
    with op.batch_alter_table("social_comments") as t:
        t.drop_column("owner_hidden_at")
