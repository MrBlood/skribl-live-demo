"""After v330: the wrapping papers an artist drew and kept (Wrap, step 2).

The owner, Dec 2 (DECISIONS.md, "Wrap, mocked", answers 2 and 3): "a way to
save wrapping papers so you could have a little library of wrappers", kept
with the account so every device has them. One row a paper, its owner's
only, as a draft is (skribl/yourpapers.py).

    public_id     the paper's id in the routes
    user_id       its owner, as the host names them
    picture       the paper as drawn (a data: URL)
    thumbnail     the shelf's small tile (a data: URL)
    drawing_json  the paper's own recording, for Draw on it
    size_bytes    what it holds, for the owner's quota

No data work: an empty table is a catalogue update (v309's lesson).
"""
from alembic import op
import sqlalchemy as sa

revision = "e4d1b7a2c935"
down_revision = "c7a3e5d91f42"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "skribl_papers",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("public_id", sa.String(length=32), nullable=False),
        sa.Column("user_id", sa.String(length=255), nullable=False),
        sa.Column("picture", sa.Text(), nullable=False),
        sa.Column("thumbnail", sa.Text(), nullable=False),
        sa.Column("drawing_json", sa.JSON(), nullable=True),
        sa.Column("size_bytes", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_skribl_papers_public_id", "skribl_papers", ["public_id"], unique=True)
    op.create_index("ix_skribl_papers_user_id", "skribl_papers", ["user_id"])
    op.create_index("ix_skribl_papers_user_created", "skribl_papers", ["user_id", "created_at"])


def downgrade():
    op.drop_table("skribl_papers")
