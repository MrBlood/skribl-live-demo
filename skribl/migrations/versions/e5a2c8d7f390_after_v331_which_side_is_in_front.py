"""After v331: which side of its paper a post has in front (FUTURE.md 6az).

A post holds a drawing, its maker's words, or both (the owner, Dec 31: "a bloob
should post without art behind it. Also, you should be able to post bloob first,
with art behind it. Either way."). Where the words are the side people meet
first, a card has to know before anybody touches it: what it rests on, what a
press does, and whether there is anything on the other side. So it is kept
beside who the words are for, a column of its own, as where a name stands is.

    front   "bloob", the words are in front and there is a drawing behind them;
            "alone", nothing is; NULL, the drawing is in front, as every row
            from before is
    comes   by what way they came ("evening"), which their record has too: a
            picture of words in front in the evening stands on a night sky, and
            a tile of another shape has to know. That record is 30 to 800 KB,
            and a page of cards reads none of it

Nullable columns with no default are a catalogue update, no data work (v309's
lesson: `Procfile` runs `alembic upgrade head` before the server starts).
Where this revision has not run, every post has its drawing in front
(skribl/bloobs.py fronts_ready).

Scoped to SkriblBase.metadata like every other revision here -- it never
touches a host's tables.
"""
from alembic import op
import sqlalchemy as sa

revision = "e5a2c8d7f390"
down_revision = "b1f4d8a62c97"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("skribl_post_bloobs", sa.Column("front", sa.String(length=8), nullable=True))
    op.add_column("skribl_post_bloobs", sa.Column("comes", sa.String(length=16), nullable=True))


def downgrade():
    op.drop_column("skribl_post_bloobs", "comes")
    op.drop_column("skribl_post_bloobs", "front")
