"""WHAT TAKES UP THE ROOM (Jan 1; the owner, of the one line the page for
whoever runs the site had, "The database holds 362 MB": "How can I tell what
takes up most of the room?").

`room_taken()` says how many bytes of the database each kind of thing Skribl
keeps takes, by what it is to a person, so that a host's page can say it beside
what the host keeps itself. It is the database's own count: PostgreSQL's
`pg_total_relation_size`, which looks at a table's files and reads no row, or
SQLite's `dbstat` where it was built with it. One number is a sum over rows, the
drawings that have their music in them, and it is of each row's stored size, which
the row says of itself: no drawing is opened (on PostgreSQL opening one parses
the whole of it).

Totals, and nobody's in particular: it names no drawing and no person.
"""
import contextlib
import sqlite3
import time

import sqlalchemy as sa

from .models import SkriblBase, SkriblPost, SkriblPostMedia, SkriblSong, session
from .storage import songs_ready

#: A kind of thing, and the tables it is kept in. What is in no kind here is "rest".
KINDS = (("drawings", ("skribl_posts",)),
         ("pictures", ("skribl_post_pictures",)),
         ("drafts", ("skribl_drafts",)),
         ("papers", ("skribl_papers", "skribl_post_papers")),
         ("bloobs", ("skribl_post_bloobs",)),
         ("music", ("skribl_songs",)))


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


def _empty(sess, dialect, whole, held):
    """What the drawings' table holds that is no drawing's, near enough: PostgreSQL's, less its indexes, what its rows say they are and a
    fifteenth of that (the wrapping of each piece, and what else a row has); SQLite's, the pages it has free."""
    if dialect == "postgresql":
        return max(0, int(whole - (sess.execute(sa.text("SELECT pg_indexes_size('skribl_posts')")).scalar() or 0) - held * 16 / 15))
    return int((sess.execute(sa.text("PRAGMA freelist_count")).scalar() or 0) * (sess.execute(sa.text("PRAGMA page_size")).scalar() or 0))


def give_room_back(wait=3):
    """A HOST'S SEAM: the room no drawing needs any longer, given back. A
    database keeps the room it was given and fills it again, so one that was full of
    songs is as large without them. This writes the drawings' table anew, and NOBODY
    CAN READ A DRAWING WHILE IT DOES: a moment for a small site, and so for a page
    that whoever runs it presses, never for a job. Whether it was done: False where
    the table was busy for `wait` seconds, and then nothing is changed.

    IT ASKS FOR THE TABLE A LITTLE AT A TIME, three tenths of a second and then half
    a second's rest: while it waits for one reader to finish, everybody who comes
    after stands behind it, and somebody's Home hung for as long as it was patient.

    Outside any transaction, on a connection of its own: end yours first, or it
    waits for it."""
    engine = session().get_bind()
    engine = getattr(engine, "engine", engine)
    try:
        if engine.dialect.name == "sqlite":      # (a file of its own, and a hand of its own on it: a host may begin every transaction itself)
            with contextlib.closing(sqlite3.connect(engine.url.database, timeout=wait, isolation_level=None)) as conn:
                conn.execute("VACUUM")
            return True
        until = time.monotonic() + wait
        with engine.connect().execution_options(isolation_level="AUTOCOMMIT") as conn:
            conn.execute(sa.text("SET lock_timeout = '300ms'"))
            try:
                while True:
                    try:
                        conn.execute(sa.text("VACUUM (FULL) skribl_posts"))
                        return True
                    except sa.exc.OperationalError:      # (somebody has it)
                        if time.monotonic() >= until:
                            return False
                        time.sleep(.5)
            finally:
                conn.execute(sa.text("RESET lock_timeout"))
    except (sa.exc.DBAPIError, sqlite3.Error):
        return False


def room_taken():
    """What Skribl keeps takes this much of the database, by kind, the most of it
    first: [{"what": "drawings", "bytes": 98_000_000, "count": 310}, ...], or []
    where the database can't say.

    what    "music", the songs, and the drawings that have one in them (it is
            most of what such a drawing weighs); "drawings", the others, with their
            photos; "pictures", the pictures of drawings that a feed shows;
            "drafts"; "papers", wrapping papers; "bloobs", the words on a
            drawing's other side; "empty", what was a drawing's and is nobody's
            now: the database keeps it and fills it again before it grows
            (give_room_back); "rest", everything else Skribl keeps
    count   how many drawings, for "music" and "drawings"; None for the rest
    """
    sess = session()
    dialect = sess.get_bind().dialect.name
    size = sa.func.pg_column_size if dialect == "postgresql" else sa.func.length
    try:
        taken = _tables(sess, dialect)
        if not taken:
            return []
        # A song is in its drawing, or in the songs' own table, each once
        # (storage.DatabaseStore): of a drawing whose song is there, what is left is the drawing.
        has = sa.func.coalesce(SkriblPost.has_audio, sa.false())
        inside = sa.and_(has, ~sa.exists().where(SkriblPostMedia.post_id == SkriblPost.id, SkriblPostMedia.media_key == SkriblSong.key)) if songs_ready() else has
        rows = sess.execute(sa.select(inside, has, sa.func.count(), sa.func.sum(size(SkriblPost.payload_json))).group_by(inside, has)).all()
        weight, songs = sum(int(b or 0) for i, _, _, b in rows if i), sum(int(n) for _, a, n, _ in rows if a)
        every = sum(int(n) for _, _, n, _ in rows)
        empty = _empty(sess, dialect, taken.get("skribl_posts", 0), sum(int(b or 0) for *_, b in rows))
    except Exception:                                            # noqa: BLE001 -- a count it cannot read is said as none
        sess.rollback()
        return []
    of = {what: sum(taken.get(t, 0) for t in tables) for what, tables in KINDS}
    of["rest"] = sum(taken.values()) - sum(of.values())
    heavy = min(weight, of["drawings"])
    of["music"] += heavy
    of["drawings"] -= heavy
    if dialect == "postgresql":      # (SQLite's is in no table: beside these)
        empty = min(empty, of["drawings"])
        of["drawings"] -= empty
    of["empty"] = empty
    many = {"music": songs, "drawings": every - songs}
    return sorted(({"what": k, "bytes": b, "count": many.get(k)} for k, b in of.items() if b), key=lambda p: -p["bytes"])
