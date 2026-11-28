"""Who can quote, taking a drawing out of a quote, and what new posts start as
(the owner's "all yes" to Talking, mocked, Nov 28; DECISIONS.md, "Who can
quote"; social/posts.py quote_open_to).

On the site's own chain (social_alembic_version); nothing of Skribl's is read
or altered.

  social_posts
    quote_by                     who can quote it: "follow", "nobody", or
                                 none (everyone), as drawback_by
    quote_detached_at            on a quote: when the maker of what it quotes
                                 took their drawing out of it
  social_people
    new_drawback_by              what a new post of theirs starts as, for
    new_quote_by                 draw-backs and for quotes (Settings)

NO DATA WORK: every new column is empty, which is how every post and person
was before. The downgrade drops them.

Revision ID: f3d8a6b20c15
Revises: e1b7c4d92a60
Create Date: 2026-11-28
"""
from alembic import op
import sqlalchemy as sa

revision = "f3d8a6b20c15"
down_revision = "e1b7c4d92a60"
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table("social_posts") as b:
        b.add_column(sa.Column("quote_by", sa.String(8), nullable=True))
        b.add_column(sa.Column("quote_detached_at", sa.DateTime(timezone=True), nullable=True))
    with op.batch_alter_table("social_people") as b:
        b.add_column(sa.Column("new_drawback_by", sa.String(8), nullable=True))
        b.add_column(sa.Column("new_quote_by", sa.String(8), nullable=True))


def downgrade():
    # Dropping a column rebuilds the table on SQLite, and the rebuild cannot
    # carry an index on an expression: the names' index (6dc6c4054756) is
    # taken off first and put back after, as it was.
    op.drop_index("ix_social_people_name_key", table_name="social_people")
    with op.batch_alter_table("social_people") as b:
        b.drop_column("new_quote_by")
        b.drop_column("new_drawback_by")
    op.create_index("ix_social_people_name_key", "social_people", [sa.text("lower(display_name)")])
    with op.batch_alter_table("social_posts") as b:
        b.drop_column("quote_detached_at")
        b.drop_column("quote_by")
