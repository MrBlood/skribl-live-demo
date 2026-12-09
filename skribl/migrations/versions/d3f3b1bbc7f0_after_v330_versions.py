"""After v330: a drawing changed by its author is a new version (Edit post).

The owner's "all yes, build it", Dec 9, to the Edit post mock, and the Nov 25
answer it stands on: "a posted drawing changed later: posted drawings don't
change; an edit makes a new version, and a draw-back keeps the version it
answered". The change is a new row; the row before it names the newest:

    replaced_by  the public id of the drawing's newest version, or NULL on
                 the newest itself (every row before this revision)

Indexed, because every listing reads only the newest rows and a drawing's
deletion finds its earlier versions by it (skribl/models.py says what an
earlier version is). No row is filled: nothing was ever changed before.

Scoped to SkriblBase.metadata like every other revision here -- it never
touches a host's tables.
"""
from alembic import op
import sqlalchemy as sa

revision = "d3f3b1bbc7f0"
down_revision = "6b5f7f94da7a"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("skribl_posts", sa.Column("replaced_by", sa.String(length=32), nullable=True))
    op.create_index("ix_skribl_posts_replaced_by", "skribl_posts", ["replaced_by"])


def downgrade():
    op.drop_index("ix_skribl_posts_replaced_by", table_name="skribl_posts")
    op.drop_column("skribl_posts", "replaced_by")
