"""After v331: how many lines a post's words are written in (FUTURE.md 6az).

In a gallery a drawing says under its name how long it was drawn in, and a Bloob
how many lines it is ("Mira Lopez · 3 lines"; the owner's yes to its picture, Dec
31). A page of tiles has to know without reading how the words were written: that
record is 30 to 800 KB, and a page of cards reads none of it. So it is counted
once, as they are kept, and is a column of its own beside `front` and `comes`.

    lines   the lines they stand in on their paper, as a picture of them shows
            them, the empty ones left out; NULL, a row from before: the lines
            they were typed in are counted instead (skribl/bloobs.py columns)

A nullable column with no default is a catalogue update, no data work (v309's
lesson: `Procfile` runs `alembic upgrade head` before the server starts). Where
this revision has not run, the typed lines are counted for every row
(skribl/bloobs.py lines_ready).

Scoped to SkriblBase.metadata like every other revision here -- it never
touches a host's tables.
"""
from alembic import op
import sqlalchemy as sa

revision = "c3e7b1a94d52"
down_revision = "e5a2c8d7f390"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("skribl_post_bloobs", sa.Column("lines", sa.Integer(), nullable=True))


def downgrade():
    op.drop_column("skribl_post_bloobs", "lines")
