"""A name as somebody signed it (the signature, the owner's pick of twenty-one
ways, Dec 28; signature.py).

On the site's own chain (social_alembic_version); nothing of Skribl's is read
or altered.

  social_signatures              a person's name as their finger drew it: its
                                 lines, when, and when an admin took it down;
                                 the newest nobody took down is theirs, and
                                 the one before it can be put back
  ix_social_signatures_person    somebody's, the newest last
  social_people
    sign_asked_at                when they were asked to sign it, once; null is
                                 never

NO DATA WORK: nobody has signed, and until they do their name is written in the
Skribl hand.

The downgrade drops both, names and all. On SQLite dropping the column rebuilds
social_people, so the names' index on an expression is taken off first and put
back after, as the chain's other column drops do.

Revision ID: 8d1f4b7e2c95
Revises: 3e9b71c4d2a8
Create Date: 2026-12-28
"""
from alembic import op
import sqlalchemy as sa

revision = "8d1f4b7e2c95"
down_revision = "3e9b71c4d2a8"
branch_labels = None
depends_on = None

BigId = sa.BigInteger().with_variant(sa.Integer(), "sqlite")


def upgrade():
    op.create_table(
        "social_signatures",
        sa.Column("id", BigId, primary_key=True),
        sa.Column("person_id", BigId, sa.ForeignKey("social_people.id", ondelete="CASCADE"), nullable=False),
        sa.Column("lines", sa.Text(), nullable=False),
        sa.Column("made_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("taken_down_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("ix_social_signatures_person", "social_signatures", ["person_id", "id"])
    with op.batch_alter_table("social_people") as b:
        b.add_column(sa.Column("sign_asked_at", sa.DateTime(timezone=True), nullable=True))


def downgrade():
    op.drop_index("ix_social_people_name_key", table_name="social_people")
    with op.batch_alter_table("social_people") as b:
        b.drop_column("sign_asked_at")
    op.create_index("ix_social_people_name_key", "social_people", [sa.text("lower(display_name)")])
    op.drop_index("ix_social_signatures_person", table_name="social_signatures")
    op.drop_table("social_signatures")
