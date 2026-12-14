"""After v331: a drawing's sharp picture, kept beside it (skribl_post_pictures.large).

The owner, Dec 13, of a drawing at rest in the feed: "The resolution on the
feed images is poor compared to what they actually look like. Can that be
fixed?" At rest the player showed the drawing's share card, 1200x630, which
gives a square drawing 492 pixels; a phone shows it about 940. The editors now
send the drawing alone, as its card shows it, up to 1600 pixels on its long
side (`thumbnailLarge`), and it is kept here alone, never in the payload:

    large  the sharp picture, a data: URL; NULL where the drawing has none

Written at post time, at Edit post (a new version is a post) and at Wrap it
again (skribl/pictures.py, wrapping.py). No data work: a drawing from before
has no sharp picture and keeps resting on its card (v309's lesson). Where
this revision has not run, nothing reads or writes the column
(pictures.large_ready).

Scoped to SkriblBase.metadata like every other revision here -- it never
touches a host's tables.
"""
from alembic import op
import sqlalchemy as sa

revision = "e41c9b7a2d58"
down_revision = "b8e2f5c1a904"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("skribl_post_pictures", sa.Column("large", sa.Text(), nullable=True))


def downgrade():
    op.drop_column("skribl_post_pictures", "large")
