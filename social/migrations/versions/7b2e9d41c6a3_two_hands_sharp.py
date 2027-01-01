"""The sharp picture of both hands, beside the small one (the owner, Dec 31, of
their own draw-back on Home, before play and after: "First looks low res?").
DECISIONS.md, "A draw-back rests as sharp as a drawing"; social/posts.py
hands_picture.

On the site's own chain (social_alembic_version); nothing of Skribl's is read
or altered.

  social_two_hands
    large            the two drawings alone, up to 1600 pixels on the long
                     side, as the editor makes one for every drawing

NO DATA WORK: empty for every draw-back made before, which rests on its card's
picture as it did. The downgrade drops it.

Revision ID: 7b2e9d41c6a3
Revises: 5c8e1a3f7d24
Create Date: 2026-12-31
"""
from alembic import op
import sqlalchemy as sa

revision = "7b2e9d41c6a3"
down_revision = "5c8e1a3f7d24"
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table("social_two_hands") as b:
        b.add_column(sa.Column("large", sa.Text(), nullable=True))


def downgrade():
    with op.batch_alter_table("social_two_hands") as b:
        b.drop_column("large")
