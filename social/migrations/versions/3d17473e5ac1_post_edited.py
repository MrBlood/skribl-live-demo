"""Edit post (the owner's "all yes, build it", Dec 9, to the Edit post mock):
when a post's words, title or drawing last changed, so "edited" can show by
its time.

On the site's own chain (social_alembic_version); nothing of Skribl's is read
or altered (a changed drawing is Skribl's newest version, skribl_posts
.replaced_by, on Skribl's own chain).

  social_posts
    edited_at    when it was last edited; none on every post from before
                 and every post as posted

NO DATA WORK HERE: nothing was ever edited before.

Revision ID: 3d17473e5ac1
Revises: 0b41d6f7908b
Create Date: 2026-12-09
"""
from alembic import op
import sqlalchemy as sa

revision = "3d17473e5ac1"
down_revision = "0b41d6f7908b"
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table("social_posts") as t:
        t.add_column(sa.Column("edited_at", sa.DateTime(timezone=True), nullable=True))


def downgrade():
    # Only the word "edited" goes: the posts keep what they were changed to.
    with op.batch_alter_table("social_posts") as t:
        t.drop_column("edited_at")
