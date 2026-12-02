"""After v330: a drawing's two pictures, kept beside it.

WHY A TABLE AND NOT A LOOK AT THE PAYLOAD, for the reason the columns before
it give (`kind`, `pages`, `canvas_w`/`canvas_h`, `line_json`, `ground`,
`on_photo`), at its sharpest. Every tile, face and player at rest shows
/s/<id>/poster, and the picture was read out of the drawing's payload by its
JSON path: on PostgreSQL the payload is plain `json`, so every read re-parsed
the whole drawing to answer with a picture of 20 to 130 KB. Measured on the
live site, the biggest drawings' pictures took 0.73 to 0.85 s each, and Home
asks for 54 (the owner, Dec 1: "it takes a long time already for the front
page to load because all the drawings take forever to load").

    post_id   the drawing (FK, cascade: it goes with its post)
    card      its `thumbnail`, as the payload holds it (a data: URL, or an
              externalising store's URL); NULL where it has none
    small     its `thumbnailSmall`, the same way

A TABLE, SO NOTHING ELSE PAYS FOR IT: the listing and every other read of a
post never load a picture they do not show.

AND NO DATA WORK HERE, which is v309's lesson, learned with two outages:
`Procfile` runs `alembic upgrade head` before the server starts, so nothing in
a revision may read the payloads. Creating an empty table is a catalogue
update. New posts write their row as they are made (creation.py); a drawing
from before is copied the first time somebody who may see its picture asks
for it (routes.py, _thumbnail_response), and until then it is read as it was.

Scoped to SkriblBase.metadata like every other revision here -- it never
touches a host's tables.
"""
from alembic import op
import sqlalchemy as sa

revision = "b5e2a9c47d18"
down_revision = "d622ae38b444"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "skribl_post_pictures",
        sa.Column("post_id", sa.Integer(), primary_key=True, autoincrement=False),
        sa.Column("card", sa.Text(), nullable=True),
        sa.Column("small", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["post_id"], ["skribl_posts.id"],
                                name="fk_post_picture_post", ondelete="CASCADE"),
    )


def downgrade():
    op.drop_table("skribl_post_pictures")
