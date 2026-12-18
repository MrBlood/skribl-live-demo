"""A person's one link (B08: the owner's "All yes", Dec 17, to its mock):
their own website or shop, shown on its own line under their bio.

On the site's own chain (social_alembic_version); nothing of Skribl's is read
or altered.

  social_people.link   an https:// web address, at most 200 characters
                       (accounts.check_link); null until they add one

NO DATA WORK: nobody has one before.

The downgrade drops the column: every link goes with it.

Revision ID: de6f49b1c068
Revises: 6503c5015f44
Create Date: 2026-12-17
"""
from alembic import op
import sqlalchemy as sa

revision = "de6f49b1c068"
down_revision = "6503c5015f44"
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table("social_people") as t:
        t.add_column(sa.Column("link", sa.String(200), nullable=True))


def downgrade():
    with op.batch_alter_table("social_people") as t:
        t.drop_column("link")
