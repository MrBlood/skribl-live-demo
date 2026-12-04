"""After v330: a wrapping paper that draws itself (Wrap, step 3, Before Play).

The owner, Dec 2 (DECISIONS.md, "Wrap, mocked", answer 6): before Play the
paper is Still, or Draws itself, "once, when it first comes into view,
fitted to about four seconds, never a loop". A paper that draws itself
needs two things beside the post that a Still one does not:

    ground        "#rrggbb", the colour the paper was drawn on: the link page
                  shows it at once, read in the statement it already makes
                  for the post, so the paper is never seen finished first
    drawing_json  the paper's own recording, for one of the artist's papers
                  (a ready-made one's is skribl/static/papers/<name>.json)

Both NULL for a Still paper, and for every row from before. Adding nullable
columns with no default is a catalogue update, no data work (v309's lesson:
`Procfile` runs `alembic upgrade head` before the server starts). Where this
revision has not run, a paper is Still (skribl/papers.py paper_draws_ready).

Scoped to SkriblBase.metadata like every other revision here -- it never
touches a host's tables.
"""
from alembic import op
import sqlalchemy as sa

revision = "f5b8d2a7c914"
down_revision = "e4d1b7a2c935"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("skribl_post_papers", sa.Column("ground", sa.String(length=7), nullable=True))
    op.add_column("skribl_post_papers", sa.Column("drawing_json", sa.JSON(), nullable=True))


def downgrade():
    op.drop_column("skribl_post_papers", "drawing_json")
    op.drop_column("skribl_post_papers", "ground")
