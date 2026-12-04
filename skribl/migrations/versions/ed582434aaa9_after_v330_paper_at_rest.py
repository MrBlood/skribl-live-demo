"""After v330: what a card knows of its paper at rest (Wrap, step 3, on a card).

A wrapped drawing's card opens it as the link page does ("the players: the
link page, Home's cards, the Gallery's chip"), and a paper that draws itself
draws itself there too. A card shows its drawing without fetching it: the
listing defers the drawing, and fetching it is a play (GET /api/skribls/<id>
counts one). So two facts of the drawing's `wrap.paper` are kept beside the
paper, where describe_posts reads them without opening the drawing:

    see    how see-through the paper is, 0 (solid) to 100. A solid one draws
           itself on its ground on a card; one the drawing shows through
           rests finished there, because its drawing is not on the card to
           show through until it plays (the link page draws it either way)
    ready  the name of one of Skribl's own papers, whose recording is
           skribl/static/papers/<name>.json; NULL for one of the artist's own

Written at post time and at Wrap it again (skribl/papers.py). Both NULL for
every row from before, which a card reads as "rests finished". Adding nullable
columns with no default is a catalogue update, no data work (v309's lesson:
`Procfile` runs `alembic upgrade head` before the server starts). Where this
revision has not run, every paper rests finished on a card
(skribl/papers.py paper_rest_ready).

Scoped to SkriblBase.metadata like every other revision here -- it never
touches a host's tables.
"""
from alembic import op
import sqlalchemy as sa

revision = "ed582434aaa9"
down_revision = "f5b8d2a7c914"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("skribl_post_papers", sa.Column("see", sa.SmallInteger(), nullable=True))
    op.add_column("skribl_post_papers", sa.Column("ready", sa.String(length=16), nullable=True))


def downgrade():
    op.drop_column("skribl_post_papers", "ready")
    op.drop_column("skribl_post_papers", "see")
