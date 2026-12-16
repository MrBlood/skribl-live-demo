"""A way back in for a lost passkey (the review's B02, A: the owner's "All
yes", Dec 16): an ask, from Sign in, for a one-time sign-in link, kept for an
admin's Invites until their link is made, Not now is said, they are back in,
or it is two weeks old.

On the site's own chain (social_alembic_version); nothing of Skribl's is read
or altered.

  social_way_back_asks   one open ask a person: whose handle was given (its
                         person, going with them), what helps an admin know
                         it is them (optional, 300 at most), and when

NO DATA WORK: nobody has asked before.

The downgrade drops the table: the asks waiting go with it, and Sign in's
"Ask for a one-time link" has nowhere to keep one.

Revision ID: 6503c5015f44
Revises: 3d17473e5ac1
Create Date: 2026-12-16
"""
from alembic import op
import sqlalchemy as sa

revision = "6503c5015f44"
down_revision = "3d17473e5ac1"
branch_labels = None
depends_on = None

BigId = sa.BigInteger().with_variant(sa.Integer(), "sqlite")


def upgrade():
    op.create_table(
        "social_way_back_asks",
        sa.Column("id", BigId, primary_key=True),
        sa.Column("public_id", sa.String(24), nullable=False),
        sa.Column("person_id", BigId, sa.ForeignKey("social_people.id", ondelete="CASCADE"), nullable=False),
        sa.Column("note", sa.String(300), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_social_way_back_asks_public_id", "social_way_back_asks", ["public_id"], unique=True)
    op.create_index("ix_social_way_back_asks_person_id", "social_way_back_asks", ["person_id"], unique=True)
    op.create_index("ix_social_way_back_asks_created_at", "social_way_back_asks", ["created_at"])


def downgrade():
    op.drop_index("ix_social_way_back_asks_created_at", table_name="social_way_back_asks")
    op.drop_index("ix_social_way_back_asks_person_id", table_name="social_way_back_asks")
    op.drop_index("ix_social_way_back_asks_public_id", table_name="social_way_back_asks")
    op.drop_table("social_way_back_asks")
