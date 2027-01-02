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
import re
import time

import sqlalchemy as sa

from .models import SkriblBase, SkriblPost, SkriblPostMedia, SkriblSong, session
from .storage import closes, in_turns, songs_ready, wants_rest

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


def _empty(sess, dialect, whole, held, many):
    """What the drawings' table holds that is no drawing's, near enough: PostgreSQL's, less its indexes, what its rows say their drawings are
    and a fifteenth of that (the wrapping of each piece), and six hundred bytes for what else each of `many` rows has; SQLite's, the pages it has free."""
    if dialect == "postgresql":
        return max(0, int(whole - (sess.execute(sa.text("SELECT pg_indexes_size('skribl_posts')")).scalar() or 0) - held * 16 / 15 - many * 600))
    return int((sess.execute(sa.text("PRAGMA freelist_count")).scalar() or 0) * (sess.execute(sa.text("PRAGMA page_size")).scalar() or 0))


#: What of a drawing's row can be long enough to be kept in pieces beside it: the drawing, and every text that may be more than a hundred letters (all but `user_id`, which is a host's own name for somebody). ALL OF IT IS BROUGHT ALONG, and not the
#: drawing alone: what one shows, in five hundred Chinese letters, stood in the last page and held 227 MB there (the fifth cold read).
_LONG = [c for c in SkriblPost.__table__.columns if isinstance(c.type, sa.JSON) or isinstance(c.type, sa.String) and (c.type.length or 10 ** 9) > 100]


def _again(s, i):
    """Drawing `i` written again as it is, by the database itself, in the caller's transaction: whether it was. Nothing of it is read or made here. Somebody has its
    row this moment: it is left where it is, and nobody is waited for.

    CARRIED PACKED, BY WAY OF A TABLE OF THE MOMENT. What is kept in pieces is moved only where it comes from elsewhere: written over itself it stays where it
    was. Through its own letters, one statement, which is how this was done until the sixth cold read (Jan 2), PostgreSQL had it in its hands unpacked, five times
    over: 91 MB for a drawing of 200,000 points, which is 3 as it is kept, and a small server (256 MB) was stopped by some. As they are, its pieces want the room they take as they are
    kept and eight megabytes, for as long as the connection is open (storage.closes), and a twelfth of the time. (It wants TEMPORARY on the database, which everybody has unless it
    has been taken from them.)"""
    if s.execute(sa.text("SELECT id FROM skribl_posts WHERE id = :i FOR NO KEY UPDATE SKIP LOCKED"), {"i": i}).first() is None:
        return False
    s.execute(sa.text("DROP TABLE IF EXISTS pg_temp.skribl_again"))      # (the one before, where the caller has kept nothing since)
    s.execute(sa.text(f"CREATE TEMPORARY TABLE skribl_again ON COMMIT DROP AS SELECT id, {', '.join(c.name for c in _LONG)} FROM skribl_posts WHERE id = :i"), {"i": i})
    return bool(s.execute(sa.text(f"UPDATE skribl_posts SET {', '.join(f'{c.name} = a.{c.name}' for c in _LONG)} FROM pg_temp.skribl_again a WHERE skribl_posts.id = a.id")).rowcount)


#: How many dead pieces PostgreSQL says it had to leave, of a table it has swept (VERBOSE), in its newer words and its older ones.
_LEFT = re.compile(r"(\d+) (?:are dead but not yet removable|dead row versions cannot be removed yet)")


@contextlib.contextmanager
def _hearing(own):
    """What the database says on the connection `own` meanwhile, a list of texts: psycopg's way, a handler, which is taken off it again; or
    psycopg2's, a list of its own that keeps what it was told before, which is emptied first (an old sweep's word was heard as the new one's)."""
    said = []
    if hasattr(own, "add_notice_handler"):
        hear = lambda d: said.append("\n".join(t for t in (d.message_primary, d.message_detail) if t))      # noqa: E731
        own.add_notice_handler(hear)
        try:
            yield said
        finally:
            own.remove_notice_handler(hear)
    elif isinstance(getattr(own, "notices", None), list):
        del own.notices[:]
        yield said
        said.extend(own.notices)
    else:
        yield said


def _left(said):
    """Of all a sweep said: how many dead pieces of drawings it had to leave, for somebody who has had something open since before they went. None, where it
    never came to them: the database told whoever asked that the table is not theirs to sweep. (Nothing heard at all, or said in another language,
    is taken to have left none; but the pieces' own table is named in every one.)"""
    its = [t for t in said if "pg_toast" in t]
    return None if said and not its else sum(int(n) for t in its for n in _LEFT.findall(t))


def _sweep():
    """A plain VACUUM of the drawings' table, and of what is kept beside it: what was let go of is room again, and the end of the file is cut off
    where nothing is in it. It keeps nobody out, but for the moment in which that is done: a tenth of a second, on a slow server. One of PostgreSQL's own
    at it gives way in a second; whatever else has it for five is left to it.

    INDEX_CLEANUP ON, or the end is often not cut off at all: where it finds only a few dead pieces, PostgreSQL leaves their names in the pages
    for another time, and a page with a name in it is not empty. (Tried here, a table like live's: 397 MB, and 359 after all of it; with this, 138 to 149, four times in four.)

    How many dead pieces it had to leave, AS IT SAYS ITSELF, VERBOSE (_left). (Its statistics say so too, and were asked until the fourth cold read:
    every other connection hands in its own dead rows late, a second or ten after, so with people only playing drawings the button stopped, and said
    that the database was in use, when nobody had it.) None, and it was not done: somebody's own VACUUM has the table, or an index is being made
    on it, or it is not ours to sweep."""
    engine = session().get_bind()
    engine = getattr(engine, "engine", engine)
    try:
        with engine.connect().execution_options(isolation_level="AUTOCOMMIT") as conn:
            patient = conn.execute(sa.text("SHOW lock_timeout")).scalar()
            conn.execute(sa.text("SET lock_timeout = '5s'"))
            try:
                with _hearing(conn.connection.driver_connection) as said:
                    conn.execute(sa.text("VACUUM (VERBOSE, INDEX_CLEANUP ON) skribl_posts"))
            finally:
                conn.execute(sa.text("SELECT set_config('lock_timeout', :was, false)"), {"was": patient})      # (as the host has it, or whoever is handed this connection next is refused in five seconds)
        return _left(said)
    except sa.exc.DBAPIError:
        return None


def _spare(s):
    """(How much is empty where the drawings' pieces are kept, how much they take, and the largest drawing), on PostgreSQL. A drawing is kept in
    pieces beside its row, and those are what can be brought to the front. One of less than a quarter of a page is IN its row, and a row written again stays in
    its own page: so what is empty among the rows themselves is not counted, since none of it can be given back this way. (It was: a site of tiny
    drawings, three in four of them taken back, had all of them written again at every press, and was never done: the fourth cold read.)
    Of each drawing, only what its row says its size is, and its long texts'."""
    sizes = [sa.func.coalesce(sa.func.pg_column_size(getattr(SkriblPost, c.name)), 0) for c in _LONG]
    held, most = s.execute(sa.select(sa.func.coalesce(sa.func.sum(sum(sizes[1:], sizes[0])), 0), sa.func.coalesce(sa.func.max(sa.func.pg_column_size(SkriblPost.payload_json)), 0))).one()
    there = s.execute(sa.text("SELECT pg_relation_size(reltoastrelid) FROM pg_class WHERE oid = 'skribl_posts'::regclass")).scalar() or 0
    return max(0, int(there - int(held) * 16 / 15)), int(held), int(most)


def _near(empty, held, most):
    """As near as it comes: to go on would only move about what is at the front already, and where there was nothing to give, make the table larger.
    And so is less room than the largest drawing takes: written again it may well go to the end, and hold all that is empty under it there. (Asked
    for all the same, it wrote hundreds of drawings again at every press, and was never done: the third cold read. Where a drawing stands is not
    asked, since nobody but the database's own master may: so where the largest is at the front, what is empty behind it stays as well.)"""
    return empty * 12 < held or empty <= most


#: So many dead pieces left by a sweep (two thousand bytes each) are two hundred thousand bytes nobody can have yet: nothing, as it goes, where a go lets go of a
#: megabyte at the least. (At the very end one is as bad as many: give_room_back.)
STUCK = 100


def _clear(few=STUCK, tries=3):
    """The table swept, and what was let go of room again: whether it is, all but so `few` pieces of it. Whoever is only playing a drawing has done with it
    in a moment, so where more was left it is swept again, `tries` times in all, half a second apart, before it is said that somebody has had something
    open since before; and past the third, only while it is five seconds since the first was begun, since a sweep takes a slow server a while. (Nothing of the caller's own may be
    open as this is called: that is somebody too, and holds the one connection some hosts have.)"""
    began = time.monotonic()
    for again in range(tries):
        if again > 2 and time.monotonic() - began > 5:
            break
        if again:
            time.sleep(.5)
        left = _sweep()
        if left is None:
            return False
        if left < few:
            return True
    return False


def _whole(s):
    return int(s.execute(sa.text("SELECT pg_total_relation_size('skribl_posts')")).scalar() or 0)


@in_turns
def give_room_back(before=None, seconds=2.0, commit=None, log=None):
    """A HOST'S SEAM: the room no drawing needs any longer, given back to the disk, A
    LITTLE AT A TIME, and nobody waits but whoever wants that one drawing while it is
    written, and everybody for a tenth of a second as the end is cut off (_sweep):
    {"written": how many drawings this time (one that somebody had in hand all along is
    counted, and stands where it stood), "before": where to go on from,
    "left": how many there still are, "more": whether there are any, "waits" and "rests":
    below}. A page for whoever runs a site asks it again, from `before`, until
    there is no more, as it asks put_songs_away.

    A DATABASE KEEPS THE ROOM IT WAS GIVEN, and what is empty in the drawings' table
    is for drawings alone: a song goes in its own. Only what is empty AT THE END of a
    table's file goes back to the disk. So each drawing is written again as it is, the
    newest first: its bytes go in the first empty room there is, and the end comes
    free. That is the database's own doing (_again), so a drawing is the same to the
    letter after it, and whatever stops it halfway leaves it the same.
    Before the first, as it goes, and at the end of each go, a plain VACUUM (_sweep).

    "waits": IT STOPPED, SINCE SOMEBODY HAS HAD THE DATABASE OPEN SINCE BEFORE (a
    hand on it, a long look at it). For as long as that stands nothing let
    go of is room yet, and each drawing written again is more, not less: the table
    would grow by all of them, at every press (the cold read: 73 MB each time, until a
    small disk was full and people's posts were refused). So it is asked after each
    sweep whether what was let go of is there still (_clear), and the first time after
    a megabyte of it, or one drawing where the first is larger. A go that leaves the
    table a megabyte larger than it found it is the last too; and so is one whose VACUUM something
    else kept out (somebody's own, or an index being made, or a table that is not yours
    to sweep), since nothing would be room after it either. Ask again another time.

    "rests": IT HAS STOPPED FOR THE DISK'S SAKE, with `log` bytes of the database's own
    log still to put away (storage.wants_rest): none may have been written this time. Ask
    again from `before` (None, where it had not begun) in a little while, and again,
    until it goes on: five to ten minutes, as PostgreSQL comes.

    ONE THAT SOMEBODY HAS IN THAT MOMENT (a play counting itself, for a few hundredths
    of a second) is not waited for, but it holds all that is empty under it: so it is
    asked again before the go is over, a few times. And whoever plays, changes or takes
    back one while it is being written waits for that one, as for any save of it: on a
    tenth of a processor, about a second where it has three megabytes in it, and four
    where it has ten. (With its song gone from it, hardly one has.)

    NOT BY WRITING THE TABLE ANEW, which is one word (VACUUM FULL), and was how this
    did it until it was read cold (Jan 1). For as long as that runs nobody can see a
    drawing: half a minute, on the tenth of a processor a small database has, with the
    host's own health check unanswered. It wants room for a second copy; where the
    disk had not got it, PostgreSQL stopped. And whoever pressed it twice had it twice.

    PostgreSQL alone: what is empty in an SQLite file is anybody's, a song's too, and
    there is nothing to give. `commit`, your session's own, is called after every
    drawing; without it one is written, and that is all."""
    s = session()
    nothing = {"written": 0, "before": before or 0, "left": 0, "more": False, "waits": False, "rests": False}
    if s.get_bind().dialect.name != "postgresql":
        return nothing
    began, some = time.monotonic(), sa.select(SkriblPost.id, sa.func.pg_column_size(SkriblPost.payload_json)).order_by(SkriblPost.id.desc())
    some = some if before is None else some.where(SkriblPost.id < before)
    if wants_rest(log):
        left = len(s.execute(some).all())
        return dict(nothing, before=before, left=left, more=left > 0, rests=left > 0)
    if before is None and commit is not None:
        commit()
        if not _clear():      # (the songs may have been moved a moment ago with something open since before: then nothing at all is written)
            return dict(nothing, waits=True)
    empty, held, most = _spare(s)
    if _near(empty, held, most):
        return nothing
    began_at, rows, passed = _whole(s), s.execute(some).all(), []
    written, since, first, enough, waits, full = 0, 0, before is None, False, False, False

    def again(i):
        """Drawing `i` written again, and kept: whether it was. (And `full`, whether the database's log has had enough for now: asked before it is kept, so that
        nothing of this session's own is open as the table is swept.)"""
        nonlocal full
        if commit is not None:
            closes(s)
        was = _again(s, i)
        full = wants_rest(log)
        if commit is not None:
            commit()
        return was
    for i, size in rows:
        if written and (commit is None or full or time.monotonic() - began > seconds):
            break
        # NO MORE IS WRITTEN THAN AN EIGHTH OF THE ROOM THERE IS (a megabyte at the least, sixteen at the most) before what has been let go of
        # is made room again: a table fills from the front after each sweep, and past the room there is, at the end, which it then holds there.
        # AND A MEGABYTE THE FIRST TIME: if somebody has had something open since before this began, that is where it is found out.
        if since and since + (size or 0) > (1_000_000 if first else min(16_000_000, max(1_000_000, empty // 8))):
            waits = not _clear() or _whole(s) > began_at + 1_000_000
            since, first, (empty, held, most) = 0, False, _spare(s)
            commit()
            if waits or _near(empty, held, most):
                enough = True
                break
        if not again(i):
            passed.append(i)
        written, before, since = written + 1, i, since + (size or 0)
    if commit is not None:
        if passed and not waits:      # (what has been let go of is room again first, or these would be put at the very end, and hold it there)
            _sweep()
            for _ in range(8):
                if not passed:
                    break
                time.sleep(.05)
                passed = [i for i in passed if not again(i)]
        commit()
        if not waits:
            # AT THE VERY END ONE DEAD PIECE IS AS BAD AS MANY: in the last page, it holds all that is empty before it. So once all of them are written it is swept until
            # none is left, eight times and some five seconds at the most; and if one is left even so, it is done all the same where it is as near as it comes. (With a hundred let pass there too, two goes in fourteen with people
            # reading were said to be done, and nothing had been cut off: the fifth cold read.)
            over = enough or written == len(rows)
            waits = not (_clear(1, 8) or _near(*_spare(s)) if over else _clear()) or _whole(s) > began_at + 1_000_000
        commit()
    left = 0 if enough or waits else len(rows) - written
    return {"written": written, "before": before or 0, "left": left, "more": left > 0, "waits": waits, "rests": full and left > 0}


def room_taken():
    """What Skribl keeps takes this much of the database, by kind, the most of it
    first: [{"what": "drawings", "bytes": 98_000_000, "count": 310}, ...], or []
    where the database can't say.

    what    "music", the songs, and the drawings that have one in them (it is
            most of what such a drawing weighs); "drawings", the others, with their
            photos; "pictures", the pictures of drawings that a feed shows;
            "drafts"; "papers", wrapping papers; "bloobs", the words on a
            drawing's other side; "empty", what was a drawing's and is nobody's
            now: the database keeps it, and drawings fill it again before it
            grows (give_room_back); "rest", everything else Skribl keeps
    count   how many drawings, for "music" and "drawings"; None for the rest
    to_give for "empty" alone: how much of it give_room_back could give back to
            the disk now. 0 where it is hardly any, where the largest drawing
            takes more than all of it (_near), and on SQLite, where what is empty
            is anybody's. Less than "empty" where drawings are tiny: what is empty
            among their rows is filled by others, and stays (_spare)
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
        bytes_ = size(SkriblPost.payload_json)
        rows = sess.execute(sa.select(inside, has, sa.func.count(), sa.func.sum(bytes_)).group_by(inside, has)).all()
        weight, songs = sum(int(b or 0) for i, _, _, b in rows if i), sum(int(n) for _, a, n, _ in rows if a)
        every, held = sum(int(n) for _, _, n, _ in rows), sum(int(b or 0) for *_, b in rows)
        empty = _empty(sess, dialect, taken.get("skribl_posts", 0), held, every)
        spare = _spare(sess) if dialect == "postgresql" else (0, 0, 0)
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
    give = {"empty": {"to_give": 0 if _near(*spare) else spare[0]}}
    return sorted(({"what": k, "bytes": b, "count": many.get(k), **give.get(k, {})} for k, b in of.items() if b), key=lambda p: -p["bytes"])
