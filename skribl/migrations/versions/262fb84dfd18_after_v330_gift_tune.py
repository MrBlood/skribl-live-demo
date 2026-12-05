"""After v330: the gift's tune, kept beside its paper (Wrap, step 4).

The owner, Dec 2 (DECISIONS.md, "Wrap, mocked", answers 9 and 10): a wrap in
paper can carry a tune, "silent until the Open tap; the gift's tune plays as
the paper comes off and glides into the drawing's own music". It is chosen on
the Post sheet as a drawing's music is, and "belongs to the wrap, as
See-through does", so a paper can play different songs on different drawings.
One column beside the paper:

    tune   the tune, a data: URL, as the paper's picture is kept: the players
           ask for it alone (/s/<id>/paper/tune) when the gift is opened, so
           neither the listing nor a play of the drawing carries it

NULL for a paper that plays no tune, and for every row from before. Adding a
nullable column with no default is a catalogue update, no data work (v309's
lesson: `Procfile` runs `alembic upgrade head` before the server starts).
Where this revision has not run, a paper plays no tune (skribl/papers.py
paper_tune_ready).

Scoped to SkriblBase.metadata like every other revision here -- it never
touches a host's tables.
"""
from alembic import op
import sqlalchemy as sa

revision = "262fb84dfd18"
down_revision = "ed582434aaa9"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("skribl_post_papers", sa.Column("tune", sa.Text(), nullable=True))


def downgrade():
    op.drop_column("skribl_post_papers", "tune")
