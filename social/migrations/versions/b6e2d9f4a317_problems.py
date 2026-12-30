"""A problem somebody told us about (Report a problem, the owner's "Just that
dead end", Dec 29; problems.py).

On the site's own chain (social_alembic_version); nothing of Skribl's is read
or altered.

  social_problems                    what went wrong, in the words of whoever
                                     met it, and what their page said of
                                     itself; done_at, when an admin marked it
                                     done. It goes with its teller's account
  ix_social_problems_public_id       its address in a form
  ix_social_problems_open            the ones still open, newest first
  ix_social_problems_person_id, _done_by_id
                                     the foreign keys, for a leaving

NO DATA WORK: the table is new and empty. The downgrade drops it, and what was
told with it.

Revision ID: b6e2d9f4a317
Revises: 8d1f4b7e2c95
Create Date: 2026-12-29
"""
from alembic import op
import sqlalchemy as sa

revision = "b6e2d9f4a317"
down_revision = "8d1f4b7e2c95"
branch_labels = None
depends_on = None

BigId = sa.BigInteger().with_variant(sa.Integer(), "sqlite")


def upgrade():
    op.create_table(
        "social_problems",
        sa.Column("id", BigId, primary_key=True),
        sa.Column("public_id", sa.String(length=24), nullable=False),
        sa.Column("person_id", BigId, sa.ForeignKey("social_people.id", ondelete="CASCADE"), nullable=True),
        sa.Column("place", sa.String(length=16), nullable=False),
        sa.Column("words", sa.Text(), nullable=False),
        sa.Column("details", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("done_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("done_by_id", BigId, sa.ForeignKey("social_people.id", ondelete="SET NULL"), nullable=True),
    )
    op.create_index("ix_social_problems_public_id", "social_problems", ["public_id"], unique=True)
    op.create_index("ix_social_problems_open", "social_problems", ["done_at", "created_at"])
    op.create_index("ix_social_problems_person_id", "social_problems", ["person_id"])
    op.create_index("ix_social_problems_done_by_id", "social_problems", ["done_by_id"])


def downgrade():
    op.drop_table("social_problems")
