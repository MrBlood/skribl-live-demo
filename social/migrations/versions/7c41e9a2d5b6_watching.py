"""Watching, your own replay settings (N4: the owner's "All yes, build it",
Dec 19, to its mock): how drawings play for a person, kept with the account.

On the site's own chain (social_alembic_version); nothing of Skribl's is read
or altered.

  social_people
    watch_start                  "fit" or "drawn"; null is the artist's pick
    watch_sound                  "on"; null is off until the speaker is tapped
    watch_self                   "tap"; null is as they open (a drawing's own
                                 page, BloobToob and a new letter play)

NO DATA WORK: every column is empty, which is how drawings played before.

The downgrade drops the three. On SQLite that rebuilds social_people, so the
names' index on an expression is taken off first and put back after, as the
chain's other column drops do.

Revision ID: 7c41e9a2d5b6
Revises: 01264d275672
Create Date: 2026-12-19
"""
from alembic import op
import sqlalchemy as sa

revision = "7c41e9a2d5b6"
down_revision = "01264d275672"
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table("social_people") as b:
        b.add_column(sa.Column("watch_start", sa.String(8), nullable=True))
        b.add_column(sa.Column("watch_sound", sa.String(8), nullable=True))
        b.add_column(sa.Column("watch_self", sa.String(8), nullable=True))


def downgrade():
    op.drop_index("ix_social_people_name_key", table_name="social_people")
    with op.batch_alter_table("social_people") as b:
        b.drop_column("watch_self")
        b.drop_column("watch_sound")
        b.drop_column("watch_start")
    op.create_index("ix_social_people_name_key", "social_people", [sa.text("lower(display_name)")])
