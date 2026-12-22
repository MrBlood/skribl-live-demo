"""How fast your profile picture draws (the owner, Dec 21: "Also add choose how
fast your profile pic draws", and to 2, 3 or 5 seconds, "Your picks!").

On the site's own chain (social_alembic_version); nothing of Skribl's is read
or altered.

  social_people
    face_secs                    how many seconds a person's drawn face takes
                                 to draw itself on their profile: 2 or 5; null
                                 is 3, where everybody starts

NO DATA WORK: the column is empty, which is 3 seconds for every face (they drew
at four times their pace, or within five seconds, before).

The downgrade drops it. On SQLite that rebuilds social_people, so the names'
index on an expression is taken off first and put back after, as the chain's
other column drops do.

Revision ID: 3e9b71c4d2a8
Revises: a544b015e729
Create Date: 2026-12-21
"""
from alembic import op
import sqlalchemy as sa

revision = "3e9b71c4d2a8"
down_revision = "a544b015e729"
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table("social_people") as b:
        b.add_column(sa.Column("face_secs", sa.Integer(), nullable=True))


def downgrade():
    op.drop_index("ix_social_people_name_key", table_name="social_people")
    with op.batch_alter_table("social_people") as b:
        b.drop_column("face_secs")
    op.create_index("ix_social_people_name_key", "social_people", [sa.text("lower(display_name)")])
