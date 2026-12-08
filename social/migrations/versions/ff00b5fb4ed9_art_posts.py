"""Art posts (the map, part three: the owner's "all yes, go", Dec 8;
docs/SOCIAL-SITE.md section 81): a drawing posted as art, on its own, its
title its words.

On the site's own chain (social_alembic_version); nothing of Skribl's is read
or altered.

  social_posts
    is_art                     true for an art post: the drawing alone, posted
                               as art; kept for good, as is_quote and
                               is_drawback are
    ck_social_posts_art_alone  an art post is a drawing and nothing else: no
                               words of the post's own (its title is its
                               drawing's, Skribl's), no quote, no draw-back

NO DATA WORK: every post from before stays a post. (The drawings shown
outside a post become art posts in a step of their own, through Skribl's
seams, never here.)

The downgrade refuses while any art post is there: a post with no words and
a drawing is a post again only if somebody says so, and nothing here deletes
one.

Revision ID: ff00b5fb4ed9
Revises: d4a9e7b31c08
Create Date: 2026-12-08
"""
from alembic import context, op
import sqlalchemy as sa

revision = "ff00b5fb4ed9"
down_revision = "d4a9e7b31c08"
branch_labels = None
depends_on = None

#: models.ART_ALONE, said here as it stood when this ran.
ART_ALONE = "NOT is_art OR (skribl_id IS NOT NULL AND words = '' AND NOT is_quote AND NOT is_drawback)"


def upgrade():
    with op.batch_alter_table("social_posts") as t:
        t.add_column(sa.Column("is_art", sa.Boolean(), nullable=False, server_default=sa.false()))
        t.create_check_constraint("ck_social_posts_art_alone", ART_ALONE, postgresql_not_valid=True)


def downgrade():
    if not context.is_offline_mode():
        held = op.get_bind().execute(sa.text("SELECT 1 FROM social_posts WHERE is_art LIMIT 1")).first()
        if held is not None:
            raise RuntimeError("The site holds art posts, which going down has no room for. Nothing here deletes"
                               " them: stay at ff00b5fb4ed9.")
    with op.batch_alter_table("social_posts") as t:
        t.drop_constraint("ck_social_posts_art_alone", type_="check")
        t.drop_column("is_art")
