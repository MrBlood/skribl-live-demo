"""Your signed-in devices (N7: the owner's "Yes to all", Dec 20, to its
mock): one row a sign-in, which Settings' Signing out lists, and which lets
a person sign one device out from another.

On the site's own chain (social_alembic_version); nothing of Skribl's is read
or altered.

  social_signins
    public_id      a sign-in's own id, for the form that signs it out
                   (ix_social_signins_public_id, unique).
    person_id      whose sign-in it is. Goes with them (ON DELETE CASCADE,
                   the net under signins.drop_person_signins).
    mark           a keyed hash of the sign-in cookie's random part, the one
                   the device's nudges carry: every request finds its own row
                   by it (ix_social_signins_mark, unique).
    kind           phone, tablet or computer.
    device         what it is: "iPhone", "Windows computer"; null if unknown.
    browser        "Safari", "Edge", "Home Screen app"; null if unknown.
    signed_in_on   the day it signed in.
    seen_on        the last day it was used.
    ended          signed out (here, or from another device): its cookie is
                   nobody's.
    ix_social_signins_person_id   a person's sign-ins.

NO DATA WORK: a new table, empty. A device signed in before it is given its
row the next time it opens a page, its day from its cookie's own signed time
(security.current_person).

The downgrade drops the table: Settings' Signing out goes back to its two
buttons, every sign-in staying as it is.

Revision ID: a544b015e729
Revises: 7c41e9a2d5b6
Create Date: 2026-12-20
"""
from alembic import op
import sqlalchemy as sa

revision = "a544b015e729"
down_revision = "7c41e9a2d5b6"
branch_labels = None
depends_on = None

BigId = sa.BigInteger().with_variant(sa.Integer(), "sqlite")


def upgrade():
    op.create_table(
        "social_signins",
        sa.Column("id", BigId, primary_key=True),
        sa.Column("public_id", sa.String(24), nullable=False),
        sa.Column("person_id", BigId, sa.ForeignKey("social_people.id", ondelete="CASCADE"), nullable=False),
        sa.Column("mark", sa.String(64), nullable=False),
        sa.Column("kind", sa.String(8), nullable=False),
        sa.Column("device", sa.String(24), nullable=True),
        sa.Column("browser", sa.String(24), nullable=True),
        sa.Column("signed_in_on", sa.Date(), nullable=False),
        sa.Column("seen_on", sa.Date(), nullable=False),
        sa.Column("ended", sa.Boolean(), nullable=False, server_default=sa.false()),
    )
    op.create_index("ix_social_signins_public_id", "social_signins", ["public_id"], unique=True)
    op.create_index("ix_social_signins_mark", "social_signins", ["mark"], unique=True)
    op.create_index("ix_social_signins_person_id", "social_signins", ["person_id"])


def downgrade():
    op.drop_index("ix_social_signins_person_id", table_name="social_signins")
    op.drop_index("ix_social_signins_mark", table_name="social_signins")
    op.drop_index("ix_social_signins_public_id", table_name="social_signins")
    op.drop_table("social_signins")
