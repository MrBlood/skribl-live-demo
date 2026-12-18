"""A person's one link (B08: the owner's "All yes", Dec 17, to its mock):
their own website or shop, shown on its own line under their bio.

On the site's own chain (social_alembic_version); nothing of Skribl's is read
or altered.

  social_people.link   an https:// web address, at most 200 characters
                       (accounts.check_link); null until they add one

NO DATA WORK: nobody has one before.

The downgrade drops the column: every link goes with it. On SQLite that
rebuilds the table, so the names' index on an expression is taken off first
and put back after, as the chain's other column drops do.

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
    # Dropping a column rebuilds the table on SQLite, and the rebuild cannot
    # carry an index on an expression: the names' index (6dc6c4054756) is
    # taken off first and put back after, as it was (d4a9e7b31c08,
    # f3d8a6b20c15). Without it the chain could not go back past here.
    op.drop_index("ix_social_people_name_key", table_name="social_people")
    with op.batch_alter_table("social_people") as t:
        t.drop_column("link")
    op.create_index("ix_social_people_name_key", "social_people", [sa.text("lower(display_name)")])
