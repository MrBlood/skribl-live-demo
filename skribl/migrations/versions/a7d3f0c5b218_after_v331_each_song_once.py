"""After v331: each song kept once (the owner's "Yes", Jan 1; FUTURE.md 6bq).

A drawing with music was three megabytes of song and a few hundred kilobytes of
drawing in one row, and so was every draw-back on it and every version of it
before a change: on Blooby's own page for whoever runs it, 219 of 362 MB were
drawings with music. A song has a row of its own now, named by what is in it, and
a drawing names the song (skribl_post_media, which is there already).

    key      sha-256 of the bytes, and their kind ("....wav")
    data     the sound
    size     how many bytes, so that counting them reads none
    kept_at  when somebody last put it away

NO SONG IS MOVED HERE (v309's lesson: `Procfile` runs `alembic upgrade head`
before the server starts): a table is made, with nothing in it. Where this
revision has not run, every song stays in its drawing (skribl/storage.py
songs_ready).

Scoped to SkriblBase.metadata like every other revision here -- it never
touches a host's tables.
"""
from alembic import op
import sqlalchemy as sa

revision = "a7d3f0c5b218"
down_revision = "c3e7b1a94d52"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "skribl_songs",
        sa.Column("key", sa.String(length=80), primary_key=True),
        sa.Column("data", sa.LargeBinary(), nullable=False),
        sa.Column("size", sa.Integer(), nullable=False),
        sa.Column("kept_at", sa.DateTime(timezone=True), nullable=False),
    )
    if op.get_bind().dialect.name == "postgresql":
        # Kept as it is: PostgreSQL would try to squeeze each one first, and sound doesn't squeeze.
        op.execute("ALTER TABLE skribl_songs ALTER COLUMN data SET STORAGE EXTERNAL")


def downgrade():
    # A song here is nowhere else. Whoever goes back past this puts them back into their drawings first.
    if op.get_bind().execute(sa.text("SELECT 1 FROM skribl_songs LIMIT 1")).first():
        raise RuntimeError("skribl_songs holds songs that are in no drawing: dropping it would lose them.")
    op.drop_table("skribl_songs")
