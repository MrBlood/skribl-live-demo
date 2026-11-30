"""Draw-backs on Home: the answers line's tiles (the owner's 2 and "What each
person added", Nov 29, to the Draw-backs on Home mock; DECISIONS.md).

On the site's own chain (social_alembic_version); nothing of Skribl's is read
or altered.

  social_answer_tiles   what one person added to a drawing, cut close: the
                        small picture their editor made of their own lines
                        as they posted a draw-back (Skribl's
                        lib/postedcard.js tile), one row a draw-back, going
                        with the post

NO DATA WORK: a draw-back from before has no tile, and the answers line shows
it whole.

The downgrade drops the table; the answers line then shows every draw-back
whole.

Revision ID: c5e8b2d7f413
Revises: a7c3e9d15b42
Create Date: 2026-11-29
"""
from alembic import op
import sqlalchemy as sa

revision = "c5e8b2d7f413"
down_revision = "a7c3e9d15b42"
branch_labels = None
depends_on = None

BigId = sa.BigInteger().with_variant(sa.Integer(), "sqlite")


def upgrade():
    op.create_table(
        "social_answer_tiles",
        sa.Column("post_id", BigId, sa.ForeignKey("social_posts.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("picture", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )


def downgrade():
    op.drop_table("social_answer_tiles")
