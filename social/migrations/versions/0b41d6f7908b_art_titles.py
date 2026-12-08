"""Art posts' titles, found by Search (a bug from step 2c, Dec 8): an art post
has no words of its own, and Search reads a post's words; its title is its
drawing's, kept in Skribl, which the site's Search cannot read for a drawing
that is a post's (unlisted). So a drawing shown outside a post, findable by
its title until step 2c made it an art post, was found by its maker's name
alone after.

On the site's own chain (social_alembic_version); nothing of Skribl's is read
or altered.

  social_posts
    title    an art post's title, the site's copy of its drawing's own
             (posts.post_new and art.adopt set the two together); none on
             every other post

NO DATA WORK HERE: the art posts from before the column get theirs from
Skribl through its seams (`flask social art --write`, art.fill, at each
start), never from its tables here.

Revision ID: 0b41d6f7908b
Revises: ff00b5fb4ed9
Create Date: 2026-12-08
"""
from alembic import op
import sqlalchemy as sa

revision = "0b41d6f7908b"
down_revision = "ff00b5fb4ed9"
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table("social_posts") as t:
        t.add_column(sa.Column("title", sa.String(80), nullable=True))


def downgrade():
    # A copy: Skribl keeps every art post's title, so nothing is lost by going down.
    with op.batch_alter_table("social_posts") as t:
        t.drop_column("title")
