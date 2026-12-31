"""A face that blinks (moving profile pictures, Dec 31; blink.py): what
somebody drew once more, right over their drawn face, their eyes closed.

On the site's own chain (social_alembic_version); nothing of Skribl's is read
or altered.

  social_blinks              a person's, over one face of theirs: its lines and
                             which of the face's go for them, when, and when an
                             admin took it off
  ix_social_blinks_person    somebody's, the newest last

NO DATA WORK: every face there is keeps its eyes open until its person draws
them closed.

The downgrade drops the table, drawings and all: every face goes back to what
it was, which it never stopped being.

Revision ID: 5c8e1a3f7d24
Revises: b6e2d9f4a317
Create Date: 2026-12-31
"""
from alembic import op
import sqlalchemy as sa

revision = "5c8e1a3f7d24"
down_revision = "b6e2d9f4a317"
branch_labels = None
depends_on = None

BigId = sa.BigInteger().with_variant(sa.Integer(), "sqlite")


def upgrade():
    op.create_table(
        "social_blinks",
        sa.Column("id", BigId, primary_key=True),
        sa.Column("person_id", BigId, sa.ForeignKey("social_people.id", ondelete="CASCADE"), nullable=False),
        sa.Column("face_id", sa.String(32), nullable=False),
        sa.Column("lines", sa.Text(), nullable=False),
        sa.Column("made_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("taken_down_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("ix_social_blinks_person", "social_blinks", ["person_id", "id"])


def downgrade():
    op.drop_index("ix_social_blinks_person", table_name="social_blinks")
    op.drop_table("social_blinks")
