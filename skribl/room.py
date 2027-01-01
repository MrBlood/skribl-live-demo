"""WHAT TAKES UP THE ROOM (Jan 1; the owner, of the one line the page for
whoever runs the site had, "The database holds 362 MB": "How can I tell what
takes up most of the room?").

`room_taken()` says how many bytes of the database each kind of thing Skribl
keeps takes, by what it is to a person, so that a host's page can say it beside
what the host keeps itself. It is the database's own count: PostgreSQL's
`pg_total_relation_size`, which looks at a table's files and reads no row, or
SQLite's `dbstat` where it was built with it. One number is a sum over rows, the
drawings that have music with them, and it is of each row's stored size, which
the row says of itself: no drawing is opened (on PostgreSQL opening one parses
the whole of it).

Totals, and nobody's in particular: it names no drawing and no person.
"""
import sqlalchemy as sa

from .models import SkriblBase, SkriblPost, session

#: A kind of thing, and the tables it is kept in. What is in no kind here is "rest".
KINDS = (("drawings", ("skribl_posts",)),
         ("pictures", ("skribl_post_pictures",)),
         ("drafts", ("skribl_drafts",)),
         ("papers", ("skribl_papers", "skribl_post_papers")),
         ("bloobs", ("skribl_post_bloobs",)))


def _tables(sess, dialect):
    """{table: bytes} of Skribl's own tables, each with its indexes and what is kept beside it."""
    names = list(SkriblBase.metadata.tables)
    if dialect == "postgresql":
        rows = sess.execute(sa.text("SELECT relname, pg_total_relation_size(oid) FROM pg_class WHERE relkind = 'r' AND pg_table_is_visible(oid)")).all()
        return {n: int(b) for n, b in rows if n in names}
    if dialect == "sqlite":
        rows = sess.execute(sa.text("SELECT m.tbl_name, sum(d.pgsize) FROM dbstat d JOIN sqlite_master m ON m.name = d.name GROUP BY m.tbl_name")).all()
        return {n: int(b) for n, b in rows if n in names}
    return {}


def room_taken():
    """What Skribl keeps takes this much of the database, by kind, the most of it
    first: [{"what": "drawings", "bytes": 98_000_000, "count": 310}, ...], or []
    where the database can't say.

    what    "music", the drawings that have music with them (a song is most of
            what such a drawing weighs); "drawings", the others, with their
            photos; "pictures", the pictures of drawings that a feed shows;
            "drafts"; "papers", wrapping papers; "bloobs", the words on a
            drawing's other side; "rest", everything else Skribl keeps
    count   how many, for "music" and "drawings"; None for the rest
    """
    sess = session()
    dialect = sess.get_bind().dialect.name
    size = sa.func.pg_column_size if dialect == "postgresql" else sa.func.length
    try:
        taken = _tables(sess, dialect)
        if not taken:
            return []
        has = sa.func.coalesce(SkriblPost.has_audio, sa.false())
        kept = {bool(a): (int(n), int(b or 0)) for a, n, b in sess.execute(
            sa.select(has, sa.func.count(), sa.func.sum(size(SkriblPost.payload_json))).group_by(has)).all()}
    except Exception:                                            # noqa: BLE001 -- a count it cannot read is said as none
        sess.rollback()
        return []
    of = {what: sum(taken.get(t, 0) for t in tables) for what, tables in KINDS}
    of["rest"] = sum(taken.values()) - sum(of.values())
    songs, heavy = kept.get(True, (0, 0))
    of["music"] = min(heavy, of["drawings"])
    of["drawings"] -= of["music"]
    many = {"music": songs, "drawings": kept.get(False, (0, 0))[0]}
    return sorted(({"what": k, "bytes": b, "count": many.get(k)} for k, b in of.items() if b), key=lambda p: -p["bytes"])
