"""After v331: what a drawing shows, for somebody who can't see it (FUTURE.md 6ay, B07).

A drawing was read aloud as "Play Theo's drawing, drawn in 32 sec": whose it is
and how long it took, and nothing of what is on it. Its maker can say so in a
few words now, and one nobody has described says what it knows by itself, the
colors it is drawn in (skribl/telling.py; the owner's Yes, Dec 30).

    told    the few words its maker wrote; NULL where nobody has
    inks    "black pink purple", the most of it first; "" for none; NULL means
            "not looked yet"

NO DATA WORK HERE, which is v309's lesson, learned with two outages: `Procfile`
runs `alembic upgrade head` before the server starts, so nothing in a revision
may read the drawings. Two nullable columns with no default are a catalogue
update. New posts carry their colors from the moment this ships (creation.py);
one from before has them from its next play, which has the drawing in hand
(routes.py get_skribl). Until then it says how long it took.

Scoped to SkriblBase.metadata like every other revision here -- it never
touches a host's tables.
"""
from alembic import op
import sqlalchemy as sa

revision = "b1f4d8a62c97"
down_revision = "c3e8b5f1a764"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("skribl_posts", sa.Column("told", sa.Text(), nullable=True))
    op.add_column("skribl_posts", sa.Column("inks", sa.String(length=80), nullable=True))


def downgrade():
    op.drop_column("skribl_posts", "inks")
    op.drop_column("skribl_posts", "told")
