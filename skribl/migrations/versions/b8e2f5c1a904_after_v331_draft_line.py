"""After v331: a draft's line, for a list that never reads the drawing.

The Studio (the owner's big idea, Dec 12, and round two's "All yes": "9
sittings", "over 3 weeks") lists a person's drafts without their drawings
(skribl.list_drafts defers them: a Studio of a hundred pieces would pull
every whole drawing over the wire), yet each says how long it took and in how
many sittings. So, as a post's `line_json` does for a feed, a draft keeps

    line_json  {"drawn": ms, "sittings": n, "over": ms}, each only when known:
               written at every save (skribl/drafts.py _draft_line), NULL for
               a Flip and for every draft saved before this revision, which
               the Studio reads as "not said" and says what it can without

Adding a nullable column with no default is a catalogue update, no data work
(v309's lesson: `Procfile` runs `alembic upgrade head` before the server
starts). Nothing is backfilled: a draft says its sittings once it is saved
again.

Scoped to SkriblBase.metadata like every other revision here -- it never
touches a host's tables.
"""
from alembic import op
import sqlalchemy as sa

revision = "b8e2f5c1a904"
down_revision = "d3f3b1bbc7f0"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("skribl_drafts", sa.Column("line_json", sa.Text(), nullable=True))


def downgrade():
    op.drop_column("skribl_drafts", "line_json")
