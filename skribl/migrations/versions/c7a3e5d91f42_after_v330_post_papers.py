"""After v330: a drawing's wrapping paper, kept beside it (Wrap, step 2).

The owner, Dec 1: "We should allow the artist to wrap their art", then
wrapping paper (DECISIONS.md, "Wrap, mocked", answer 2). The paper lies over
the drawing before Play; the drawing's own `wrap` says how see-through it is,
and the picture of the paper alone is kept here, as the drawing's two
pictures are kept in skribl_post_pictures (b5e2a9c47d18), so no listing and
no play of the drawing carries it.

    post_id   the drawing (FK, cascade: it goes with its post)
    picture   the paper, stretched to the drawing's shape (a data: URL)

No data work: an empty table is a catalogue update (v309's lesson). Scoped
to SkriblBase.metadata like every other revision here.
"""
from alembic import op
import sqlalchemy as sa

revision = "c7a3e5d91f42"
down_revision = "b5e2a9c47d18"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "skribl_post_papers",
        sa.Column("post_id", sa.Integer(), primary_key=True, autoincrement=False),
        sa.Column("picture", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["post_id"], ["skribl_posts.id"],
                                name="fk_post_paper_post", ondelete="CASCADE"),
    )


def downgrade():
    op.drop_table("skribl_post_papers")
