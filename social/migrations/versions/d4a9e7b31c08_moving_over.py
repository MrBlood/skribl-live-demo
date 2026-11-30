"""Moving on a person's page: what somebody who picks Moving there sees first
(Draw-backs, round two: the owner's "default yes", Nov 30, to the mock;
DECISIONS.md).

On the site's own chain (social_alembic_version); nothing of Skribl's is read
or altered.

  social_people
    moving_over                  "week" (the past seven days), or none (all
                                 time, the default), as Settings' "Moving on
                                 your page" says

NO DATA WORK: the new column is empty, which is all time, as everybody's
Moving starts.

Revision ID: d4a9e7b31c08
Revises: c5e8b2d7f413
Create Date: 2026-11-30
"""
from alembic import op
import sqlalchemy as sa

revision = "d4a9e7b31c08"
down_revision = "c5e8b2d7f413"
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table("social_people") as b:
        b.add_column(sa.Column("moving_over", sa.String(8), nullable=True))


def downgrade():
    # Dropping a column rebuilds the table on SQLite, and the rebuild cannot
    # carry an index on an expression: the names' index (6dc6c4054756) is
    # taken off first and put back after, as it was (f3d8a6b20c15).
    op.drop_index("ix_social_people_name_key", table_name="social_people")
    with op.batch_alter_table("social_people") as b:
        b.drop_column("moving_over")
    op.create_index("ix_social_people_name_key", "social_people", [sa.text("lower(display_name)")])
