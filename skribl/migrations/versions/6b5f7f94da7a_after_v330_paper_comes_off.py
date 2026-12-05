"""After v330: how a paper comes off, kept beside it (the Gallery's turned corner).

The owner, Dec 5, of the Gallery's mocks of a wrapped drawing at rest: D, the
paper's bottom-right corner turned back the way Peel starts, "D is nice if it's
peel". So a tile turns its paper's corner back only where the paper comes off
by peeling, and a tile shows its drawing without opening it (the listing
defers the drawing), so the fact is kept beside the paper, where
describe_posts reads it, as `see` and `ready` are:

    comes_off  "peel", "lift", "slide" or "unwrap": the drawing's
               `wrap.paper.off`, Peel where it names none (wrapping.PAPER_OFF)

Written at post time and at Wrap it again (skribl/papers.py). Every row from
before is filled here from its drawing, so a paper posted before this
revision turns its corner as one posted after: one UPDATE over the papers'
rows (wrapped drawings alone), each reading one path of its drawing (SQLite's
json_extract, PostgreSQL's #>>), anything but the three other ways read as
Peel, as the players read a paper that names none. Where this revision has
not run, no tile turns a corner (skribl/papers.py paper_off_ready).

Scoped to SkriblBase.metadata like every other revision here -- it never
touches a host's tables.
"""
from alembic import op
import sqlalchemy as sa

revision = "6b5f7f94da7a"
down_revision = "262fb84dfd18"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("skribl_post_papers", sa.Column("comes_off", sa.String(length=8), nullable=True))
    posts = sa.table("skribl_posts", sa.column("id", sa.Integer), sa.column("payload_json", sa.JSON))
    papers = sa.table("skribl_post_papers", sa.column("post_id", sa.Integer),
                      sa.column("comes_off", sa.String(length=8)))
    said = (sa.select(posts.c.payload_json[("wrap", "paper", "off")].as_string())
            .where(posts.c.id == papers.c.post_id).scalar_subquery())
    op.execute(papers.update().values(
        comes_off=sa.case((said.in_(("lift", "slide", "unwrap")), said), else_="peel")))


def downgrade():
    op.drop_column("skribl_post_papers", "comes_off")
