"""After v331: a drawing's own words, its Bloob, kept beside its post (FUTURE.md 6az, step 3).

The owner, Dec 19 and 26 of the idea, and Dec 27 of the order: "Flip next, then
posts". A drawing in the Pad or in Flip can have words on the back of its paper;
a post may carry them, for everybody who sees it or just for its maker. They
are kept here, never in the drawing, so nothing that reads a drawing can hand
on words that are one person's (skribl/bloobs.py says all of it).

    post_id   the post (FK, cascade: they go with it)
    text      the words as they were typed
    doc_json  how they are written, and how they were
    who       "all" where they go with the post; anything else ("me") is just
              for its maker, and never sent to anybody else

No data work: an empty table is a catalogue update (v309's lesson). Where this
revision has not run, a post keeps no words and says so (bloobs.bloobs_ready).

Scoped to SkriblBase.metadata like every other revision here -- it never
touches a host's tables.
"""
from alembic import op
import sqlalchemy as sa

revision = "a4d7e1c95b20"
down_revision = "e41c9b7a2d58"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "skribl_post_bloobs",
        sa.Column("post_id", sa.Integer(), primary_key=True, autoincrement=False),
        sa.Column("text", sa.Text(), nullable=False),
        sa.Column("doc_json", sa.JSON(), nullable=False),
        sa.Column("who", sa.String(length=8), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["post_id"], ["skribl_posts.id"],
                                name="fk_post_bloob_post", ondelete="CASCADE"),
    )


def downgrade():
    op.drop_table("skribl_post_bloobs")
