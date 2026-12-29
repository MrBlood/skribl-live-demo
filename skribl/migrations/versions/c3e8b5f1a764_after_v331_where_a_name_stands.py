"""After v331: where a maker's name stands on a drawing that has words (FUTURE.md 6az).

A drawing with words of its own can carry its maker's name in place of the
paper's two tabs (docs/INTEGRATION.md, "Their maker's name"), and touched, its
lines become them. It stands at the bottom right, unless its maker slid it
somewhere else as they posted, or something was drawn there already (the
owner's "All yes", Dec 29). A card draws a name before anybody touches it, and
reads who the words are for and never the words: so where it stands is kept
beside that, a column of its own.

    place   how far across and how far down, of the room it has: "0 1" is the
            bottom left, "1 0" the top right, up to four places after the
            point; NULL is the bottom right, as every row from before is

A nullable column with no default is a catalogue update, no data work (v309's
lesson: `Procfile` runs `alembic upgrade head` before the server starts).
Where this revision has not run, every name stands at the bottom right
(skribl/bloobs.py places_ready).

Scoped to SkriblBase.metadata like every other revision here -- it never
touches a host's tables.
"""
from alembic import op
import sqlalchemy as sa

revision = "c3e8b5f1a764"
down_revision = "a4d7e1c95b20"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("skribl_post_bloobs", sa.Column("place", sa.String(length=16), nullable=True))


def downgrade():
    with op.batch_alter_table("skribl_post_bloobs") as batch:
        batch.drop_column("place")
