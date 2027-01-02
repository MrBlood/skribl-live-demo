"""EACH SONG KEPT ONCE (FUTURE.md 6bq; the owner, Jan 1: "Yes", to "Shall I make Blooby keep each song once...?").

   1. ONCE: three drawings with one song, a draw-back on one and a change to another hold one song between them, byte for byte what was sent, and weigh what a drawing weighs; a photo stays in its drawing;
      and whoever is handed one is handed it as ever, with its song in it.
   2. TOGETHER OR NOT AT ALL: a post that is not made leaves no song, and a song is there as soon as its post is. The first after a start goes at once, on one connection.
   3. GONE WITH THE LAST: taken back from one it stays for the others, and from the last it goes in the same moment: a post deleted, a song taken out of one, a person gone.
   4. TWO AT ONCE, on a database that can have two: somebody takes back the last drawing with a song as somebody else posts it, and it is there for them.
   5. WHO MAY HEAR IT: whoever may see one of the drawings it is in, and nobody else, by the drawing's own rule: a block, one taken down, one only its maker has.
   6. HOW IT IS HANDED OUT: asked about every time and sent once; a piece of it where a piece is asked for; and read half a megabyte at a time.
   7. THE VERSION TO GO BACK TO puts nothing in: a new song stays in its drawing; one that is there is played, carried along by a change, drawn back on and let go.
   8. A SITE WHOSE TABLE IS NOT THERE YET is as it was.
   9. THE ROOM CARD counts songs where they are, and a drawing as a drawing.
  10. NOBODY IS EVER IN SOMEBODY ELSE'S WAY, AND NO SONG IS LEFT THAT NOBODY HOLDS (the two cold reads, Jan 1): the drawing's row first and then its songs, by their names, everywhere; a song let go
      once the deletion is in, with nobody waited for; a host that goes back on it, or says it a piece at a time; a post that comes to nothing, a drawing taken back as its song is moved, a person
      leaving, two changes at once, two songs changed for each other, the last two drawings that have one, a sweep; and a change that names its song on a hundred pages.
  11. FROM BEFORE: a drawing with its song inside has it moved, and is handed out the same; where the database refuses, or its song can't be read, it is as it was, to the letter. A play moves none.
  12. ...TWO AT ONCE: somebody plays one as it is moved; its maker changes it, or takes it back, as its turn comes.
  13. ALL of them, a few at a time, for whoever runs the site: whoever may see them, an earlier version that is kept for a draw-back on it; and two tabs take turns.
  14. THE ROOM CARD'S BUTTON, in a browser: how it goes, stopped and gone on with, one that can't be moved, a page left open too long; the room given back, or still to give; and how it rests, and
      goes on by itself.
  15. THE ROOM ITSELF: a few drawings at a time, each the same to the letter after it, with nobody made to wait; and how much of it is said to be empty.
      One drawing with nowhere to go; something open since before, found out after a megabyte.
  16. WHAT A PLAY HOLDS as it puts a song back: made once however often it is named, and three times its size at the most.
  17. WHAT THE GIVING BACK DECIDES, asked a thing at a time of a database that says what it is told to: how much before it sweeps, when it stops and what it says, when it rests.
  18. ...AND POSTGRESQL'S OWN WORD for those: how much log stands and what rests for it, somebody changing a drawing between a sweep and what is asked after it, a host with one connection, and
      drawings so small that they are in their rows; carried packed, on a connection that is closed with it.

A site of its own (harness/namesite.py). SONGSONCE_ONLY=<n>[,<m>] runs those parts.
"""
import base64
from datetime import datetime, timedelta, timezone
import json
import os
import random
import re
import struct
import threading
import time

os.environ.pop("SKRIBL_SONGS_ONCE", None)      # (as it is where nobody says anything: on, and part 1 is red where it isn't)

from namesite import (app, Asks, BASE, db, drawing, juno, line, OWN, owner, person, photo, Rows, sa, VIOLET, WIDE)  # noqa: E402
import skribl.storage as storage  # noqa: E402
from skribl import read_payload, room_taken  # noqa: E402
from skribl.models import SkriblPost, SkriblPostMedia, SkriblSong  # noqa: E402
from skribl.describing import with_songs  # noqa: E402
from skribl.validation import _iter_media_items  # noqa: E402

R = Rows("SONGSONCE", __file__)
part, check = R.part, R.check
kit = person("kit", "Kit Vale")
STORE = app.blueprints["skribl"].skribl_media_store
PG = OWN.url.startswith("postgres")
#: There was nothing to give back, and nothing was done.
NOTHING = {"written": 0, "before": 0, "left": 0, "more": False, "waits": False, "rests": False}
LOG, storage.LOG = storage.LOG, float("inf")      # (how much log the server has to put away is every suite's doing on it: whether to rest is asked in parts 11, 17 and 18, and nowhere else)


def wav(seed, n=60_000):
    """Sound of its own: nothing in it is anywhere else."""
    pcm = random.Random(seed).randbytes(n)
    return b"RIFF" + struct.pack("<I", 36 + n) + b"WAVEfmt " + struct.pack("<IHHIIHH", 16, 1, 1, 22050, 22050, 1, 8) + b"data" + struct.pack("<I", n) + pcm


def url(raw, kind="audio/wav"):
    return f"data:{kind};base64," + base64.b64encode(raw).decode()


def tune(raw, kind="audio/wav", **more):
    return {"data": url(raw, kind), "name": "a song.wav", "trimStart": 0, "trimEnd": 2, **more}


def with_song(raw, kind="audio/wav", words="With a song", who=juno, **kw):
    p = drawing(**kw)
    p["frames"][0]["music"] = tune(raw, kind)
    a = Asks(who).post("/posts", {"words": words, "payload": p})
    assert a and a.get("ok"), a
    return a["post"]


def one(sql, **k):
    with OWN.connect() as c:
        return c.execute(sql, tuple(k.values())).fetchone()


def rows(sql, *a):
    with OWN.connect() as c:
        return c.execute(sql, a).fetchall()


def sid_of(pid):
    return one("select skribl_id from social_posts where public_id = ?", p=pid)[0]


def kept(pid):
    """What is kept of a drawing: its row as it is, and the songs it names."""
    with app.app_context():
        row = db.session.execute(sa.select(SkriblPost).where(SkriblPost.public_id == sid_of(pid))).scalar_one()
        keys = db.session.execute(sa.select(SkriblPostMedia.media_key).where(SkriblPostMedia.post_id == row.id)).scalars().all()
        return json.dumps(row.payload_json), keys


def songs():
    """{key: bytes} of every song there is."""
    with app.app_context():
        return {k: bytes(d) for k, d in db.session.execute(sa.select(SkriblSong.key, SkriblSong.data))}


def name(raw, kind="audio/wav"):
    return STORE.key_for(raw, kind)


def hear(key, who=None, **h):
    return Asks(who).c.get("/media/" + key, base_url=BASE, headers=h)


MINE = [line(VIOLET, (.1, .9), (.9, .9))]


@part(1)
def _():
    a = wav("one")
    before = set(songs())
    pids = [with_song(a, words=w) for w in ("First", "Second", "Third")]
    back = Asks(owner).post("/posts", {"words": "", "draw_back": pids[0], "payload": drawing(lines=MINE)})["post"]
    edit = Asks(juno).post(f"/p/{pids[1]}/edit", {"payload": {**drawing(lines=MINE), "frames": [dict(drawing(lines=MINE)["frames"][0], music=tune(a))]}})
    rows = {k: kept(p) for k, p in zip(("first", "second", "third", "drawn back on", "changed"), (*pids, back, edit.get("post") or pids[1]))}
    new = {k: v for k, v in songs().items() if k not in before}
    check("one song in three drawings, in a draw-back on one of them and in another changed since, is kept once, and is what was sent, byte for byte", new == {name(a): a} and all(k == [name(a)] for _, k in rows.values()), json.dumps([[k, len(v)] for k, v in new.items()] + [[k, v[1]] for k, v in rows.items()]))
    plain = len(kept(Asks(juno).post("/posts", {"words": "No song", "payload": drawing()})["post"])[0])
    check("...and each of them weighs what the drawing weighs without one, naming where its song is", all(len(v[0]) < plain + 400 and f'/media/{name(a)}' in v[0] and "data:audio" not in v[0] for v in rows.values()), json.dumps([plain, {k: len(v[0]) for k, v in rows.items()}]))
    with_song(a, "audio/x-wav")
    with_song(a, "audio/wave")
    check("the same sound said to be another kind of WAV is the same song", set(songs()) - before == {name(a)}, json.dumps(sorted(songs())))
    p = drawing(photo=photo())
    p["frames"][0]["music"] = tune(wav("two"))
    pid = Asks(juno).post("/posts", {"words": "Both", "payload": p})["post"]
    doc, keys = kept(pid)
    check("a drawing's photo stays in its drawing, and only its song is beside it", "data:image/jpeg;base64," in doc and "data:audio" not in doc and keys == [name(wav("two"))], json.dumps([len(doc), keys]))
    with app.app_context():
        whole = [read_payload(sid_of(pid), viewer_id=owner[1], inline_media=i)["frames"][0]["music"]["data"] == url(wav("two")) for i in (True, False)]
    check("...and a host that reads one has the sound in it, to be posted again or not", whole == [True, True], json.dumps(whole))
    kinds = {}
    for i, (said, is_) in enumerate({"audio/wav": "audio/wav", "audio/mpeg": "audio/mpeg", "audio/mp3": "audio/mpeg", "audio/mp4": "audio/mp4", "audio/x-m4a": "audio/mp4", "audio/m4a": "audio/mp4",
                                     "audio/webm": "audio/webm", "audio/ogg": "audio/ogg", "audio/opus": "audio/opus", "audio/aac": "audio/aac", "audio/flac": "audio/flac"}.items()):
        raw = wav(f"kind {i}", 9_000)
        with app.test_request_context("/", base_url=BASE):
            at, key = STORE.put_data_url(url(raw, said))
            db.session.commit()
            got = with_songs({"frames": [{"music": {"data": at}}]})["frames"][0]["music"]["data"]
            STORE.delete_key(key)
            db.session.commit()
        if got != url(raw, is_):
            kinds[said] = got[:40]
    check("whatever kind it is, an iPhone's own recording too, it is handed out as the kind it is", not kinds, json.dumps(kinds))
    top = drawing()
    top["music"] = tune(wav("at the top"))
    pid = Asks(juno).post("/posts", {"words": "At the top", "payload": top})["post"]
    doc, keys = kept(pid)
    played = app.test_client().get(f"/api/skribls/{sid_of(pid)}", base_url=BASE).get_json()["skribl"]
    check("one that is the whole drawing's and not a page's is kept the same way, and handed out with the sound in it", keys == [name(wav("at the top"))] and "data:audio" not in doc and played["music"]["data"] == url(wav("at the top")), json.dumps([len(doc), keys, str(played.get("music"))[:80]]))

    def handed(pid, more=""):
        return Asks(juno).c.get(f"/api/skribls/{sid_of(pid)}{more}", base_url=BASE).get_json()["skribl"]
    row = kept(pids[0])
    kinds, STORE._kinds = STORE._kinds, ()
    try:
        as_ever = with_song(a, words="First")
        inside = url(a) in kept(as_ever)[0]
    finally:
        STORE._kinds = kinds
    now, was = [handed(pids[0], m) for m in ("", "?for=edit", "?for=wrap")], [handed(as_ever, m) for m in ("", "?for=edit", "?for=wrap")]
    check("WHOEVER IS HANDED A DRAWING IS HANDED IT AS EVER, its song in it, to play, to change or to wrap: the same answer as where a song is in its drawing", inside and now == was and all(p["frames"][0]["music"]["data"] == url(a) for p in now), json.dumps([[len(json.dumps(p)) for p in x] for x in (now, was)]))
    check("...and what is kept is not written over by it", kept(pids[0]) == row and "data:audio" not in row[0], json.dumps(len(row[0])))


@part(2)
def _():
    raw = wav("never")
    bad = drawing()
    bad["frames"][0]["music"] = tune(raw)
    bad["frames"][0]["photo"] = {"data": "data:image/png;base64,AAAA"}
    r = Asks(juno).ask("/posts", {"words": "No", "payload": bad})
    with app.test_request_context("/", base_url=BASE):
        from skribl import create_post
        p = drawing()
        p["frames"][0]["music"] = tune(raw)
        made = create_post(p, author_id=juno[1])
        during = db.session.execute(sa.select(SkriblSong.size).where(SkriblSong.key == name(raw))).scalar()
        db.session.rollback()
    check("a drawing that is refused, and one whose post is not made after all, leave no song behind", r.status_code == 400 and bool(made.public_id) and during == len(raw) and name(raw) not in songs(), json.dumps([r.status_code, during, name(raw) in songs()]))
    # THE FIRST SONG ANYBODY POSTS AFTER A START, when nothing is known of the tables yet: five megabytes of it, on the one connection from beginning to end. (Whether another table was there
    # had been asked by a second, with the song half written: SQLite's file is shut by then, and it waited five seconds for itself. Main's own suites found it, and no cold read: each had warmed
    # its servers first.)
    out, most = [0], [0]
    took, gave = lambda *_: (out.__setitem__(0, out[0] + 1), most.__setitem__(0, max(most[0], out[0]))), lambda *_: out.__setitem__(0, out[0] - 1)
    for known in (storage._songs_ready, storage._pending_media_ready):
        known.clear()
    with app.app_context():
        pool = db.engine
    sa.event.listen(pool, "checkout", took)
    sa.event.listen(pool, "checkin", gave)
    try:
        big, t0 = wav("the first after a start", 5_000_000), time.monotonic()
        pid = with_song(big)
        quick = time.monotonic() - t0
    finally:
        sa.event.remove(pool, "checkout", took)
        sa.event.remove(pool, "checkin", gave)
    check("the first song posted after a start, five megabytes of it, is posted at once, and on one connection from beginning to end", most[0] == 1 and quick < 4 and kept(pid)[1] == [name(big)] and name(big) in songs(), json.dumps([most[0], round(quick, 2)]))
    Asks(juno).ask(f"/p/{pid}/delete", {})


@part(3)
def _():
    a, b = wav("three"), wav("four")
    x, y = with_song(a), with_song(a)
    Asks(juno).ask(f"/p/{x}/delete", {})
    there = name(a) in songs(), hear(name(a)).status_code
    Asks(juno).ask(f"/p/{y}/delete", {})
    check("taken back from one drawing a song stays for the other, and from the last it is gone in the same moment", there == (True, 200) and name(a) not in songs() and hear(name(a)).status_code == 404, json.dumps([there, name(a) in songs(), hear(name(a)).status_code]))
    z = with_song(b)
    Asks(juno).post(f"/p/{z}/edit", {"payload": drawing()})
    check("a song taken out of the one drawing it was in is gone too", name(b) not in songs(), json.dumps([name(b) in songs(), kept(z)[1]]))
    z = with_song(a)
    Asks(juno).post(f"/p/{z}/edit", {"payload": {**drawing(), "frames": [dict(drawing()["frames"][0], music=tune(b))]}})
    check("...and where another was put in its place, that one is there and the first is not", name(b) in songs() and name(a) not in songs(), json.dumps([name(a) in songs(), name(b) in songs()]))
    gone = person("gone", "Gone Soon")
    c, c2, d = wav("five"), wav("five and a half"), wav("six")
    with_song(c, who=gone)
    with_song(c2, who=gone)
    with_song(d, who=gone)
    with_song(d)
    from skribl import delete_author
    with app.test_request_context("/", base_url=BASE):
        delete_author(gone[1])
        db.session.commit()
    check("somebody who goes takes the songs that were only theirs, and leaves the one somebody else has", not {name(c), name(c2)} & set(songs()) and name(d) in songs(), json.dumps([x in songs() for x in (name(c), name(c2), name(d))]))

    f = wav("to the studio")
    pid = with_song(f)
    back = Asks(juno).ask(f"/p/{pid}/studio", {}).status_code
    with app.app_context():
        drafts = [d if isinstance(d, str) else json.dumps(d) for (d,) in db.session.execute(sa.text("select payload_json from skribl_drafts"))]
        db.session.execute(sa.text("delete from skribl_drafts"))
        db.session.commit()
    check("sent back to the Studio, its song is in the draft, whole, and nowhere else", back == 200 and len(drafts) == 1 and url(f) in drafts[0], json.dumps([back, [len(d) for d in drafts]]))
    check("...and its row is gone with its post", name(f) not in songs(), json.dumps(name(f) in songs()))

    # The moment of its own in which a song goes: with no connection but its own, and nobody's trouble where it fails.
    g, held, was = wav("a moment of its own"), [], storage.DatabaseStore.collect

    def looks(self, on, *a, **k):
        held.append(db.engine.pool.checkedout())
        return was(self, on, *a, **k)
    pid = with_song(g)
    storage.DatabaseStore.collect = looks
    try:
        gone = Asks(juno).ask(f"/p/{pid}/delete", {}).status_code
    finally:
        storage.DatabaseStore.collect = was
    check("whether anybody still has a song is asked once the request has given its own connection back, so nobody waits for a second one", gone == 200 and held == [1] and name(g) not in songs(), json.dumps([gone, held, name(g) in songs()]))

    def fails(self, *a, **k):
        raise sa.exc.OperationalError("select", {}, Exception("the line went"))
    h_ = wav("not this time")
    pid = with_song(h_)
    storage.DatabaseStore.collect = fails
    try:
        gone = Asks(juno).ask(f"/p/{pid}/delete", {}).status_code
    finally:
        storage.DatabaseStore.collect = was
    stays = name(h_) in songs()
    with app.app_context():
        db.session.execute(sa.update(SkriblSong).where(SkriblSong.key == name(h_)).values(kept_at=datetime.now(timezone.utc) - timedelta(hours=3)))
        db.session.commit()
    Asks(juno).ask(f"/p/{with_song(wav('the next'))}/delete", {})
    check("a song that could not be let go then is nobody's trouble: the post is gone and said so, and the song goes with the next, an hour on", gone == 200 and stays and name(h_) not in songs(), json.dumps([gone, stays, name(h_) in songs()]))


@part(4)
def _():
    if not PG:
        check("two at once: SQLite has one writer, so there is no such moment (the postgresql lane asks it)", True)
        return
    a = wav("race")
    last = with_song(a)
    said, go, held = {}, threading.Event(), threading.Event()

    def posts_it():
        """Somebody posting the same song: it has the song's row, and has not finished."""
        with app.test_request_context("/", base_url=BASE):
            from skribl import create_post
            p = drawing()
            p["frames"][0]["music"] = tune(a)
            said["new"] = create_post(p, author_id=owner[1]).public_id
            held.set()
            go.wait(8)
            db.session.commit()

    def takes_back():
        t = time.monotonic()
        said["deleted"] = Asks(juno).ask(f"/p/{last}/delete", {}).status_code
        said["waited"] = round(time.monotonic() - t, 2)
    one_, two = threading.Thread(target=posts_it), threading.Thread(target=takes_back)
    one_.start()
    held.wait(8)
    two.start()
    time.sleep(1)
    go.set()
    one_.join(10)
    two.join(10)
    with app.app_context():
        whole = read_payload(said["new"], viewer_id=owner[1], inline_media=True)
    check("somebody takes back the last drawing with a song while somebody else is posting it: neither waits for the other, and the song is there for them", name(a) in songs() and whole["frames"][0]["music"]["data"] == url(a) and said["waited"] < .7, json.dumps({k: v for k, v in said.items()} | {"there": name(a) in songs()}))
    b = wav("race the other way")
    last = with_song(b)
    done, began = threading.Event(), threading.Event()

    def lets_go():
        with app.test_request_context("/", base_url=BASE):
            from skribl import delete_post
            delete_post(sid_of(last), author_id=juno[1])
            began.set()
            done.wait(8)
            db.session.commit()
    t1, t2 = threading.Thread(target=lets_go), threading.Thread(target=lambda: said.update(after=with_song(b, who=owner)))
    t1.start()
    began.wait(8)
    t2.start()
    time.sleep(1)
    done.set()
    t1.join(10)
    t2.join(10)
    check("...and the other way round, somebody posts it while its last drawing is going: it is put there again", name(b) in songs() and kept(said["after"])[1] == [name(b)], json.dumps([name(b) in songs(), said.get("after")]))


@part(5)
def _():
    a, b = wav("seven"), wav("eight")
    pid = with_song(a)
    out = [hear(name(a), w).status_code for w in (None, owner, kit)]
    nobody = [hear(name(b)).status_code, hear("0" * 64 + ".wav").status_code, hear("../app.py").status_code, hear(name(a)[:-4]).status_code]
    check("anybody who may see one of the drawings a song is in may hear it, signed in or not; a name nothing has, and what is no song's name, is not found", out == [200] * 3 and nobody == [404] * 4, json.dumps([out, nobody]))
    from social.models import Block
    with app.app_context():
        db.session.add(Block(blocker_id=juno[0], blocked_id=kit[0]))
        db.session.commit()
    across = [hear(name(a), w).status_code for w in (owner, kit)], Asks(kit).c.get(f"/api/skribls/{sid_of(pid)}", base_url=BASE).status_code
    other = with_song(a, who=owner)
    also = hear(name(a), kit).status_code
    Asks(owner).ask(f"/p/{other}/delete", {})
    with app.app_context():
        db.session.execute(sa.delete(Block).where(Block.blocker_id == juno[0]))
        db.session.commit()
    check("across a block it is as gone as its drawing is, and heard again in somebody else's that they may see", across == ([200, 404], 404) and also == 200, json.dumps([across, also]))
    from skribl import set_post_visibility
    with app.test_request_context("/", base_url=BASE):
        set_post_visibility(sid_of(pid), "private", author_id=juno[1])
        db.session.commit()
    mine = [hear(name(a), w).status_code for w in (None, owner, juno)]
    keeps = hear(name(a), juno).headers["Cache-Control"]
    check("one that only its maker may see is heard by its maker alone, and kept by nobody", mine == [404, 404, 200] and keeps == "private, no-store", json.dumps([mine, keeps]))
    with app.test_request_context("/", base_url=BASE):
        set_post_visibility(sid_of(pid), SkriblPost.WITHHELD, require_author=False)
        db.session.commit()
    down = [hear(name(a), w).status_code for w in (None, owner, kit, juno)]
    itself = [Asks(w).c.get(f"/api/skribls/{sid_of(pid)}", base_url=BASE).status_code for w in (None, owner, kit, juno)]
    check("and one an admin took down is heard by nobody its drawing isn't there for", down == itself and down[:3] == [404] * 3, json.dumps([down, itself]))


@part(6)
def _():
    a = wav("nine")
    with_song(a)
    r = hear(name(a))
    tag = r.headers.get("ETag")
    again = hear(name(a), **{"If-None-Match": tag or "x"})
    check("it is handed out as what it is, and asked about every time: unchanged, nothing is sent again", r.status_code == 200 and r.data == a and r.headers["Content-Type"].startswith("audio/wav") and r.headers["X-Content-Type-Options"] == "nosniff" and r.headers["Cache-Control"] == "private, no-cache" and again.status_code == 304 and not again.data, json.dumps([r.status_code, len(r.data), dict(r.headers).get("Cache-Control"), again.status_code, len(again.data)]))
    first, rest, past = hear(name(a), Range="bytes=0-1"), hear(name(a), Range="bytes=1000-"), hear(name(a), Range=f"bytes={len(a) + 5}-")
    check("a piece of it where a piece is asked for, as an iPhone asks before it plays one", (first.status_code, first.data, first.headers.get("Content-Range")) == (206, a[:2], f"bytes 0-1/{len(a)}") and (rest.status_code, rest.data) == (206, a[1000:]) and past.status_code == 416, json.dumps([first.status_code, first.headers.get("Content-Range"), rest.status_code, len(rest.data), past.status_code]))


    # READ HALF A MEGABYTE AT A TIME: asked for whole, PostgreSQL has a song in its hands five times over, and may go on holding that. And one that goes between two pieces is gone: never half a song.
    long_, asked, gone_ = wav("in pieces", 1_300_000), [], []
    with_song(long_)
    hears = lambda conn, cur, sql, *_: asked.append(sql) if "skribl_songs.data" in sql.split("FROM")[0] else None      # noqa: E731

    def goes(conn, cur, sql, *_):
        if "skribl_songs.data" in sql and not gone_:
            gone_.append(1)
            with OWN.connect() as c_:
                c_.execute("delete from skribl_songs where key = ?", (name(long_),))
    with app.test_request_context("/", base_url=BASE):
        got = []
        for listens in (hears, goes) if PG else (hears,):      # (an SQLite file is not written in by one while another is reading it)
            sa.event.listen(db.engine, "after_cursor_execute", listens)
            try:
                got.append(STORE.read(name(long_)))
            finally:
                sa.event.remove(db.engine, "after_cursor_execute", listens)
                db.session.rollback()
        STORE.put_bytes(long_, "audio/wav", name(long_))      # (and back where it was)
        db.session.commit()
    check("it is asked of the database half a megabyte at a time, and is the same to the letter; and where it goes between two pieces there is none, and never half a song",
          got[0] == (long_, "audio/wav") and len(asked) == 3 and all("substr(" in q for q in asked) and STORE.PIECE == 1 << 19 and (not PG or gone_ == [1] and got[1] is None), json.dumps([len(got[0][0]), got[0][1], [q[:60] for q in asked], gone_, got[-1] is None]))


@part(7)
def _():
    a, b = wav("ten"), wav("eleven")
    was = with_song(a)
    kinds, STORE._kinds = STORE._kinds, ()
    try:
        new = with_song(b)
        doc, keys = kept(new)
        check("the version to go back to puts no song there: a new one stays in its drawing", url(b) in doc and keys == [] and name(b) not in songs(), json.dumps([len(doc), keys]))
        heard = hear(name(a)).data == a
        back = Asks(owner).post("/posts", {"words": "", "draw_back": was, "payload": drawing(lines=MINE)})["post"]
        here = url(a) in kept(back)[0]
        _, at = kept(was)
        edit = Asks(juno).post(f"/p/{was}/edit", {"payload": {**drawing(lines=MINE), "frames": [dict(drawing(lines=MINE)["frames"][0], music=dict(tune(a), data="/media/" + at[0]))]}})
        along = kept(was)
        check("...and one that is there is heard, drawn back on with the sound in the answer, and carried along by a change that names it", heard and here and edit.get("ok") and along[1] == [name(a)] and "/media/" + name(a) in along[0], json.dumps([heard, here, edit, along[1]]))
        from skribl import replace_post
        with app.test_request_context("/", base_url=BASE):
            with db.session.no_autoflush:      # (a host's session may not write by itself what it is asked about)
                new = replace_post(sid_of(was), {**drawing(), "frames": [dict(drawing()["frames"][0], music=dict(tune(a), data="/media/" + name(a)))]}, author_id=juno[1]).public_id
            db.session.execute(sa.text("update social_posts set skribl_id = :n where public_id = :p"), {"n": new, "p": was})
            db.session.commit()
        check("...on a host whose session writes nothing by itself too", name(a) in songs() and kept(was)[1] == [name(a)], json.dumps([name(a) in songs(), kept(was)[1]]))
        Asks(juno).ask(f"/p/{was}/delete", {})
        check("...and it goes with the last that had it", name(a) not in songs(), json.dumps(name(a) in songs()))
    finally:
        STORE._kinds = kinds


@part(8)
def _():
    a = wav("twelve")
    was = storage._songs_ready.copy()
    with app.app_context():
        db.session.execute(sa.text("alter table skribl_songs rename to skribl_songs_aside"))
        db.session.commit()
    storage._songs_ready.clear()
    try:
        pid = with_song(a)
        doc, keys = kept(pid)
        gone = Asks(juno).ask(f"/p/{pid}/delete", {}).status_code
        with app.app_context():
            room = room_taken()
        check("where the table is not there yet a song is posted in its drawing, as ever, and deleted with it, and the Room card counts", url(a) in doc and keys == [] and gone in (200, 302, 303) and hear(name(a)).status_code == 404 and (any(p["what"] == "drawings" and p["bytes"] > 0 for p in room) if PG else isinstance(room, list)), json.dumps([len(doc), keys, gone, room])[:400])
    finally:
        with app.app_context():
            db.session.execute(sa.text("alter table skribl_songs_aside rename to skribl_songs"))
            db.session.commit()
        storage._songs_ready.clear()
        storage._songs_ready.update(was)


@part(9)
def _():
    if OWN.url.startswith("postgres"):
        # (PostgreSQL puts a new song where one that has gone was, once its own tidying has been round, which is when it likes: so what a song adds is asked of a table that is full)
        with OWN.connect() as c:
            for t in ("skribl_songs", "skribl_posts"):
                c.execute(f"vacuum full {t}")
    with app.app_context():
        was = {p["what"]: p for p in room_taken()}
    if not was:
        check("the Room card: this SQLite can't say how large a table is (the postgresql lane asks it)", True)
        return
    a = wav("thirteen", 900_000)
    pids = [with_song(a) for _ in range(3)]
    with app.app_context():
        now = {p["what"]: p for p in room_taken()}
    grew = {k: now[k]["bytes"] - was.get(k, {"bytes": 0})["bytes"] for k in ("music", "drawings")}
    many = now["music"]["count"] - was.get("music", {"count": 0})["count"], now["drawings"]["count"] - was["drawings"]["count"]
    check("the Room card says a song's weight once, as music, and its three drawings' as drawings; and how many drawings have one", 900_000 <= grew["music"] < 1_200_000 and 0 < grew["drawings"] < 250_000 and many == (3, 0), json.dumps([grew, many]))
    for p in pids:
        Asks(juno).ask(f"/p/{p}/delete", {})


def at_once(*whats, apart=0.0):
    """Each in a thread, and a request, of its own, a little after the one before it: what each said, or the name of what stopped it."""
    out = [None] * len(whats)

    def run(i, what):
        time.sleep(i * apart)
        try:
            with app.test_request_context("/", base_url=BASE):
                try:
                    out[i] = what()
                    db.session.commit()
                except Exception:
                    db.session.rollback()
                    raise
        except Exception as e:  # noqa: BLE001 -- said in its row
            out[i] = type(getattr(e, "orig", None) or e).__name__
    ts = [threading.Thread(target=run, args=(i, w)) for i, w in enumerate(whats)]
    [t.start() for t in ts]
    [t.join(20) for t in ts]
    return out


def orphans():
    """The songs that no drawing holds."""
    with OWN.connect() as c:
        return [r[0] for r in c.execute("select key from skribl_songs s where not exists (select 1 from skribl_post_media m where m.media_key = s.key)").fetchall()]


def moves(pid, wait=0.0, first=None):
    """What a play does to an older drawing once songs are put away: its row, and then its song moved out of it (`first`: said between the two; `wait`: that long after)."""
    row = db.session.execute(sa.select(SkriblPost).where(SkriblPost.public_id == pid).with_for_update(key_share=True)).scalar_one()
    first and first()
    time.sleep(wait)
    row.payload_json, keys = storage.externalise_payload(row.payload_json, STORE, _iter_media_items)
    db.session.add_all([SkriblPostMedia(post_id=row.id, media_key=k) for k in keys])
    db.session.flush()
    return len(keys)


def older(raw, **kw):
    """A drawing from before songs were put away: its own is inside it."""
    kinds, STORE._kinds = STORE._kinds, ()
    try:
        return with_song(raw, **kw)
    finally:
        STORE._kinds = kinds


@part(10)
def _():
    from skribl import create_post, delete_author, delete_post, replace_post
    from skribl.creation import SkriblIdempotencyRace
    had = set(orphans())
    left = lambda: sorted(set(orphans()) - had)      # noqa: E731
    sung = lambda *raws: {**drawing(), "frames": [dict(drawing()["frames"][0], music=tune(r)) for r in raws]}      # noqa: E731

    a, b = wav("key one"), wav("key two")
    with app.test_request_context("/", base_url=BASE):
        create_post(sung(a), author_id=juno[1], idempotency=("k" * 64, "one"))
        db.session.commit()
        try:
            create_post(sung(b), author_id=juno[1], idempotency=("k" * 64, "two"))
            said = "made"
        except SkriblIdempotencyRace:
            said = "refused"
        db.session.commit()      # (as the site does, whatever was answered)
    check("a post that comes to nothing, its key somebody else's by then, leaves no song", said == "refused" and name(b) not in songs() and left() == [], json.dumps([said, len(left())]))

    c = wav("many pages", 300_000)
    pid = with_song(c)
    named = lambda n: {"payload": {**drawing(lines=MINE), "playbackMode": "flip", "fps": 6, "frames": [dict(drawing(lines=MINE)["frames"][0], music={"data": "/media/" + name(c), "name": "x"}) for _ in range(n)]}}      # noqa: E731
    few, many = Asks(juno).ask(f"/p/{pid}/edit", named(3)), Asks(juno).ask(f"/p/{pid}/edit", named(120))
    check("a change may name the song it has on a few pages, and not on so many that nobody could ever have sent it: it is refused, and says why, and the drawing is as it was",
          few.status_code == 200 and many.status_code == 400 and "fewer" in str(many.get_json()) and kept(pid)[0].count("/media/") == 3, json.dumps([few.status_code, many.status_code, many.get_json(), kept(pid)[0].count("/media/")]))

    d, e = wav("left behind"), wav("left a moment ago")
    with app.app_context():
        now = datetime.now(timezone.utc)
        db.session.add_all([SkriblSong(key=name(d), data=d, size=len(d), kept_at=now - timedelta(hours=2)), SkriblSong(key=name(e), data=e, size=len(e), kept_at=now)])
        db.session.commit()
    gone = with_song(wav("any song"))
    Asks(juno).ask(f"/p/{gone}/delete", {})
    check("a song that nobody holds, and nobody has put away again for an hour, goes with the next that is let go; one put away this minute may be somebody's about to be posted, and stays", name(d) not in songs() and name(e) in songs(), json.dumps([name(d) in songs(), name(e) in songs()]))
    with app.app_context():
        db.session.execute(sa.delete(SkriblSong).where(SkriblSong.key == name(e)))
        db.session.commit()
    q = wav("gone back on")
    sid = sid_of(with_song(q))
    with app.test_request_context("/", base_url=BASE):
        delete_post(sid, author_id=juno[1])
        db.session.rollback()
        back = name(q) in songs()
        with db.session.begin_nested():      # (a host that says a piece of it at a time)
            delete_post(sid, author_id=juno[1])
        during = db.session.execute(sa.select(SkriblSong.key).where(SkriblSong.key == name(q))).first() is not None
        db.session.commit()
    check("a host that goes back on a delete has the song still; and one that made it in a savepoint has let it go once all of it is in, and not before", back and during and name(q) not in songs() and left() == [], json.dumps([back, during, name(q) in songs(), len(left())]))
    if not PG:
        check("the rest is for a database with two writers (the postgresql lane asks it)", True)
        return

    r1, r2 = wav("the last two"), wav("for each other")
    one_, two_ = sid_of(with_song(r1)), sid_of(with_song(r1, who=owner))
    out = at_once(lambda: (delete_post(one_, author_id=juno[1]), time.sleep(.5)) and "gone", lambda: delete_post(two_, author_id=owner[1]) and "gone", apart=.2)
    check("the last two drawings with one song are taken back at once: the song goes too", out == ["gone", "gone"] and name(r1) not in songs() and left() == [], json.dumps([out, name(r1) in songs()]))
    one_, two_ = sid_of(with_song(r1)), sid_of(with_song(r2, who=owner))
    out = at_once(lambda: (replace_post(one_, sung(r2), author_id=juno[1]), time.sleep(.6)) and "changed", lambda: (replace_post(two_, sung(r1), author_id=owner[1]), time.sleep(.6)) and "changed", apart=.15)
    check("two people change their songs, each for the one the other has, at once: neither is refused, and both songs are there", out == ["changed", "changed"] and {name(r1), name(r2)} <= set(songs()) and left() == [], json.dumps([out, [name(x) in songs() for x in (r1, r2)], len(left())]))

    r3 = wav("posted in between")
    one_ = sid_of(with_song(r3))
    napped = []

    def nap(conn, cur, statement, params, *_):
        """Half a second between the moment its answer is from and the moment it takes the row."""
        if "FOR UPDATE SKIP LOCKED" in statement and not napped:
            napped.append(1)
            statement = statement.replace(" ORDER BY", " AND (SELECT pg_sleep(0.6)) IS NOT NULL ORDER BY", 1)
        return statement, params
    with app.app_context():
        sa.event.listen(db.engine, "before_cursor_execute", nap, retval=True)
    try:
        out = at_once(lambda: delete_post(one_, author_id=juno[1]) and "gone", lambda: bool(create_post(sung(r3), author_id=owner[1])), apart=.25)
    finally:
        with app.app_context():
            sa.event.remove(db.engine, "before_cursor_execute", nap)
    check("its last drawing gone, and a song posted again between the asking and the letting go: it is there for them", out == ["gone", True] and napped and name(r3) in songs() and left() == [], json.dumps([out, napped, name(r3) in songs()]))

    f = wav("moved as it goes")
    pid = older(f)
    sid = sid_of(pid)
    out = at_once(lambda: moves(sid, .6), lambda: delete_post(sid, author_id=juno[1]) and "gone", apart=.25)
    check("a drawing taken back in the moment its song is being moved out of it, as it is for the minute of a deploy: the one waits for the other, and nothing stays", out == [1, "gone"] and left() == [], json.dumps([out, len(left())]))

    f2 = wav("moved out of the one that was kept")
    was = sid_of(older(f2))
    with app.test_request_context("/", base_url=BASE):
        now_ = replace_post(was, drawing(lines=MINE), author_id=juno[1], keep_previous=True).public_id
        db.session.commit()
    out = at_once(lambda: moves(was, .6), lambda: delete_post(now_, author_id=juno[1]) and "gone", apart=.25)
    check("...and the same of an earlier version, kept because a draw-back answers it, as the drawing is taken back", out == [1, "gone"] and left() == [], json.dumps([out, len(left())]))

    g = wav("the leaver's")
    x = person("leaver", "Leaver")
    with_song(g, who=x)
    two = sid_of(older(g, who=x))
    out = at_once(lambda: moves(two, 1.0), lambda: delete_author(x[1])["skribls"], apart=.3)
    check("a person leaves, two drawings of theirs with one song, as the second is played: neither is refused, and nothing of theirs stays", out == [1, 2] and left() == [] and name(g) not in songs(), json.dumps([out, len(left()), name(g) in songs()]))

    h = wav("changed as it is played")
    pid = older(h)
    sid = sid_of(pid)
    out = at_once(lambda: moves(sid, .8), lambda: len(replace_post(sid, sung(h), author_id=juno[1]).public_id) > 5, apart=.25)
    check("a change kept as the drawing is being played, the song in it the same: neither is refused", out == [1, True] and left() == [], json.dumps([out, len(left())]))

    i, j = wav("first of two"), wav("second of two")
    put = STORE.put_bytes

    def slowly(*a_, **k_):
        put(*a_, **k_)
        time.sleep(.5)
    STORE.put_bytes = slowly
    try:
        out = at_once(lambda: bool(create_post(sung(i, j), author_id=juno[1])), lambda: bool(create_post(sung(j, i), author_id=owner[1])), apart=.1)
    finally:
        del STORE.put_bytes
    check("two people post the same two songs, one the other way round, at once: both are posted", out == [True, True], json.dumps(out))

    k = wav("two changes")
    sid = sid_of(with_song(k))
    made = []

    def change(mark):
        v = replace_post(sid, {**sung(k), "title": mark}, author_id=juno[1])
        made.append(v.public_id)
        mark == "the first" and time.sleep(.6)
        return mark
    out = at_once(lambda: change("the first"), lambda: change("the second"), apart=.25)
    with app.app_context():
        newest = [r.title for r in db.session.execute(sa.select(SkriblPost).where(SkriblPost.public_id.in_(made + [sid]), SkriblPost.replaced_by.is_(None))).scalars()]
    check("two changes to one drawing at once, from two tabs: both are kept, one after the other, and the last is what it is", out == ["the first", "the second"] and newest == ["the second"], json.dumps([out, newest]))

    m = wav("swept as it is posted")
    with app.app_context():
        db.session.add(SkriblSong(key=name(m), data=m, size=len(m), kept_at=now - timedelta(days=2)))
        db.session.commit()

    def posts_it():
        pid_ = create_post(sung(m), author_id=juno[1]).public_id
        time.sleep(.8)
        return len(pid_) > 5
    out = at_once(posts_it, lambda: storage.sweep_orphans(STORE, db.session, dry_run=False), apart=.3)
    check("a sweep, as somebody posts a song that had been left for two days: theirs is not swept from under them", out == [True, []] and name(m) in songs(), json.dumps([out, name(m) in songs()]))


def from_before(raw, who=juno, words="From before", seen=False, **kw):
    """A drawing posted before songs were kept once: its song is in it. `seen`: and played today already, so that playing it counts nothing (counting
    a play takes the drawing's row by itself, and would hide what is asked here)."""
    kinds, STORE._kinds = STORE._kinds, ()
    try:
        pid = with_song(raw, who=who, words=words, **kw)
        if seen:
            play(pid)
        return pid
    finally:
        STORE._kinds = kinds


def play(pid, who=owner):
    return Asks(who).c.get(f"/api/skribls/{sid_of(pid)}", base_url=BASE)


def row_of(pid):
    return db.session.execute(sa.select(SkriblPost).where(SkriblPost.public_id == sid_of(pid))).scalar_one()


def moved_all():
    """Whatever other parts left inside a drawing, moved."""
    from skribl import put_songs_away
    with app.test_request_context("/", base_url=BASE):
        return put_songs_away(seconds=60, commit=db.session.commit)


def move(pid):
    """Its song moved where songs are, as the button moves each: whether it was."""
    with app.test_request_context("/", base_url=BASE):
        was = storage.put_away(row_of(pid))
        db.session.commit()
        return was


@part(11)
def _():
    a, b = wav("before"), wav("before, a Flip")
    pid = from_before(a)
    was, n = kept(pid), one("select count(*) from skribl_post_media where post_id = (select id from skribl_posts where public_id = ?)", p=sid_of(pid))[0]
    first, still, went, now, again = play(pid).get_json(), kept(pid), move(pid), kept(pid), play(pid).get_json()
    check("a drawing from before keeps its song in it however often it is played; moved, its song is where songs are, and whoever plays it is handed the same as whoever did before", still == was and went is True and url(a) in was[0] and n == 0 and now[1] == [name(a)] and "data:audio" not in now[0] and songs()[name(a)] == a and first["skribl"] == again["skribl"] and first["skribl"]["frames"][0]["music"]["data"] == url(a), json.dumps([len(was[0]), len(now[0]), now[1]]))
    gone = json.loads(was[0])
    gone["frames"][0]["music"]["data"] = "/media/" + name(a)
    check("...nothing else of it is changed", json.loads(now[0]) == gone)
    two = {"playbackMode": "flip", "fps": 6, "frames": [dict(drawing()["frames"][0], music=tune(b)), dict(drawing(lines=MINE)["frames"][0])], "music": tune(b)}
    kinds, STORE._kinds = STORE._kinds, ()
    try:
        flip = Asks(juno).post("/posts", {"words": "A Flip", "payload": {**drawing(), **two}})["post"]
    finally:
        STORE._kinds = kinds
    x, _w, y = play(flip).get_json()["skribl"], move(flip), play(flip).get_json()["skribl"]
    check("a Flip's song too, wherever in it that is", kept(flip)[1] == [name(b)] and "data:audio" not in kept(flip)[0] and x == y, json.dumps(kept(flip)[1]))
    was = storage.externalise_payload
    c = wav("can't")
    pid = from_before(c)
    try:
        def breaks(*_a, **_k):
            db.session.execute(sa.text("select no_such_column from skribl_songs"))
        storage.externalise_payload = breaks
        refused, r = move(pid), play(pid)
        broke = [refused, r.status_code, r.get_json()["skribl"]["frames"][0]["music"]["data"] == url(c), kept(pid)[1]]
    finally:
        storage.externalise_payload = was
    check("where the database refuses, it is left as it was, plays as it did, and is moved the next time", broke == [False, 200, True, []] and move(pid) is True and kept(pid)[1] == [name(c)], json.dumps([broke, kept(pid)[1]]))
    # A PLAY ONLY PLAYS. It moved the song too, until the sixth cold read: it had the drawing in hand, and then had it twice, and two people at two long ones stopped a small server. Nothing of a
    # drawing is taken for its song, or written, by whoever plays it, whether its song is in it, gone where songs are, or not there at all.
    plain, inside, taken, was = Asks(juno).post("/posts", {"words": "No song", "payload": drawing()})["post"], from_before(wav("only played")), [], storage._waiting_for_nobody
    storage._waiting_for_nobody = lambda s: taken.append(1) or was(s)
    try:
        heard = [play(one_).status_code for one_ in (plain, pid, inside, inside)]
        none, moved_ = len(taken), move(inside)
    finally:
        storage._waiting_for_nobody = was
    check("whoever plays a drawing takes nothing of it for its song, and moves none; the button does", heard == [200] * 4 and none == 0 and moved_ is True and len(taken) == 1 and kept(inside)[1] == [name(wav("only played"))], json.dumps([heard, none, moved_]))
    # ...AND AS IT IS MOVED IT IS READ ONCE: a long one is a hundred megabytes of the server's memory as it is read, and twice at once is twice that.
    from skribl import put_songs_away
    one_, reads = from_before(wav("read once")), []
    hears = lambda conn, cur, sql, *_: reads.append(sql) if "payload_json" in sql.split(" FROM ")[0] and sql.startswith("SELECT") else None      # noqa: E731
    with app.app_context():
        on = db.engine
    moved_all()
    one_ = from_before(wav("read once"))
    sa.event.listen(on, "after_cursor_execute", hears)
    try:
        with app.test_request_context("/", base_url=BASE):
            got = put_songs_away(after=0, seconds=60, commit=db.session.commit)
    finally:
        sa.event.remove(on, "after_cursor_execute", hears)
    check("...and as the button moves one, its drawing is read once and no more", got["moved"] == 1 and len(reads) == 1 and kept(one_)[1] == [name(wav("read once"))], json.dumps([got, len(reads)]))


def planted(raw, change):
    """A drawing from before, its row as an older Skribl might have kept it."""
    pid = from_before(raw)
    with app.app_context():
        row = db.session.execute(sa.select(SkriblPost).where(SkriblPost.public_id == sid_of(pid))).scalar_one()
        p = json.loads(json.dumps(row.payload_json))
        change(p)
        row.payload_json = p
        db.session.commit()
    return pid


@part(11)
def _():
    from skribl import put_songs_away, read_payload as whole
    moved_all()
    from skribl.mediameta import STRIPPED
    said = b"Recorded at 14 Elm Street"
    raw = wav("says where", 20_000)
    chunk = b"LIST" + struct.pack("<I", len(said) + 13) + b"INFOINAM" + struct.pack("<I", len(said)) + said + b"\0"
    raw = b"RIFF" + struct.pack("<I", len(raw) - 8 + len(chunk)) + raw[8:] + chunk

    def older_still(p):
        p.pop(STRIPPED, None)
        p["frames"][0]["music"]["data"] = url(raw)
    pid = planted(wav("says where", 20_000), older_still)
    was = kept(pid)[0]
    move(pid)
    with app.app_context():
        sent = json.dumps(whole(sid_of(pid), viewer_id=owner[1], inline_media=True))
    inside = base64.b64decode(re.search(r"data:audio/wav;base64,([^\"]+)", sent).group(1))
    check("one from before its recording's own details were taken out is put away without them, and nobody is sent them", said in base64.b64decode(re.search(r"base64,([^\"]+)", was).group(1)) and len(kept(pid)[1]) == 1 and json.loads(kept(pid)[0]).get(STRIPPED) is True and said not in songs()[kept(pid)[1][0]] and said not in inside, json.dumps([len(was), kept(pid)[1]]))
    bad = planted(wav("odd one"), lambda p: p["frames"][0]["music"].update(data="data:audio/wav;base64,UklGRg"))
    kind = planted(wav("odd kind"), lambda p: p["frames"][0]["music"].update(data=url(b"xxxxftyp3gp" + b"x" * 3000, "audio/3gpp")))
    # (...and one with letters in it that are none, and one in another alphabet, whose every - and _ was left out of it as it was put away: another song, until the seventh cold read)
    none = planted(wav("no letters"), lambda p: p["frames"][0]["music"].update(data="data:audio/wav;base64,@@@@@"))
    other = planted(wav("other letters"), lambda p: p["frames"][0]["music"].update(data="data:audio/wav;base64," + base64.urlsafe_b64encode(wav("other letters")).decode()))
    odd = (bad, kind, none, other)
    good = [from_before(wav(f"sound {i}")) for i in range(3)]
    stood = [kept(p)[0] for p in odd]
    heard = [[(lambda r: [r.status_code, r.get_json()["skribl"]["frames"][0]["music"]["data"][:40]])(play(p)) for _ in range(2)] for p in odd]
    with app.test_request_context("/", base_url=BASE):
        got = put_songs_away(seconds=60, commit=db.session.commit)
    check("a song that can't be read, or is of a kind that could not be read back, stays in its drawing, to the letter, and plays there as it did, every time; and the button passes it by, and moves the others",
          all(h[0] == h[1] and h[0][0] == 200 for h in heard) and [kept(p)[1] for p in odd] == [[]] * 4 and [kept(p)[0] for p in odd] == stood and all(kept(p)[1] for p in good) and got["moved"] == 3 and got["left"] == 4 and not got["more"], json.dumps([heard, got]))
    for p in odd:
        Asks(juno).ask(f"/p/{p}/delete", {})
    # ONE OF ITS SONGS WHERE SONGS ARE ALREADY, and the same one inside it too: changed once with the switch off, on the way back from this and here again.
    c = wav("in both")
    with_song(c)

    def half(p):
        p["music"] = dict(p["frames"][0]["music"], data="/media/" + name(c))
    pid = planted(c, half)
    with app.app_context():
        row = db.session.execute(sa.select(SkriblPost).where(SkriblPost.public_id == sid_of(pid))).scalar_one()
        db.session.add(SkriblPostMedia(post_id=row.id, media_key=name(c)))
        db.session.commit()
    move(pid)
    r = play(pid)
    doc, keys = kept(pid)
    check("one that has the song in two places, and in one of them where songs are already, has the other moved as well, and names it once", r.status_code == 200 and "data:audio" not in doc and keys == [name(c)] and r.get_json()["skribl"]["frames"][0]["music"]["data"] == url(c), json.dumps([r.status_code, keys, doc.count("/media/"), "data:audio" in doc]))
    # WHAT IS COPIED OF A DRAWING, as its song is taken out of it: what changes, and not its points (the reader: a long one took half as much again of the server's memory).
    points = [{"x": i, "y": i, "t": i} for i in range(50)]
    was = {"frames": [{"strokes": points, "music": tune(c), "background": {"color": "#fff"}}, {"strokes": points}], "music": tune(c), "kept": {"as": "it is"}}
    before = json.dumps(was)
    with app.test_request_context("/", base_url=BASE):
        now, _k = storage.externalise_payload(was, STORE, _iter_media_items)
        db.session.rollback()
    check("a drawing with its song taken out is another, and the one it came from is as it was; its points are the same ones, and not a copy of each", json.dumps(was) == before and now is not was and now["frames"][0]["music"]["data"] == now["music"]["data"] == "/media/" + name(c) and now["frames"][0]["strokes"] is points and now["frames"][1] is was["frames"][1], json.dumps([now["frames"][0]["strokes"] is points, now["music"]["data"]]))


@part(12)
def _():
    """ITS MAKER IS QUICKER THAN THE SONG: the drawing is read, and its song a statement later; and in between the maker has put another in, or taken the drawing back."""
    if not PG:
        return
    from skribl import delete_post, replace_post, read_payload as whole
    reads, had, puts = type(STORE).read, wav("it had this"), wav("and has this")
    sung = lambda p: ((p or {}).get("frames") or [{}])[0].get("music", {}).get("data") == url(puts)      # noqa: E731

    def played(old):
        r = Asks(owner).c.get(f"/api/skribls/{old}", base_url=BASE, follow_redirects=True)
        return r.status_code, sung((r.get_json(silent=True) or {}).get("skribl"))

    def read_by_a_host(old, inline=False):
        with app.test_request_context("/", base_url=BASE):
            got = whole(old, inline_media=inline)
            return got is not None, sung(got)
    out = {}
    for who in (played, read_by_a_host, lambda old: read_by_a_host(old, True)):
        for another in (True, "for themselves", False):
            old, new, went = sid_of(with_song(had)), drawing(), []
            new["frames"][0]["music"] = tune(puts)

            def its_maker():
                with app.test_request_context("/", base_url=BASE):
                    now_ = replace_post(old, new, author_id=juno[1]) if another else delete_post(old, author_id=juno[1])
                    if another == "for themselves":      # (and shown to nobody else from then on)
                        now_.post.visibility = "private"
                    db.session.commit()

            def read(self, key):      # (done, and over, as the song is about to be read)
                if not went:
                    went.append(1)
                    t_ = threading.Thread(target=its_maker)
                    t_.start()
                    t_.join(10)
                return reads(self, key)
            type(STORE).read = read
            try:
                out[f"{len(out)} {'another put in' if another is True else 'and kept to themselves' if another else 'taken back'}"] = [*who(old), len(went)]
            finally:
                type(STORE).read = reads
    check("its maker puts another song in between the reading of the drawing and of its song: whoever pressed Play has the newest, with its song, and never the one before with none; taken back just then, or kept to themselves, it is not there; and a host that reads one is answered the same",
          out == {"0 another put in": [200, True, 1], "1 and kept to themselves": [404, False, 1], "2 taken back": [404, False, 1], "3 another put in": [True, True, 1], "4 and kept to themselves": [False, False, 1], "5 taken back": [False, False, 1],
                  "6 another put in": [True, True, 1], "7 and kept to themselves": [False, False, 1], "8 taken back": [False, False, 1]}, json.dumps(out))
    # WHAT COUNTS AS GONE: a song's own address in this table, where the sound should be; and nothing else that is no sound.
    import skribl.describing as describing
    at = lambda data, photo=None: {"frames": [{"strokes": [], "music": {"data": data}, **({"photo": {"data": photo}} if photo else {})}]}      # noqa: E731
    song_, pic = "/media/" + name(had), "/media/" + name(had).rsplit(".", 1)[0] + ".png"
    cases = {"its address": at(song_), "one beside the pages": {"frames": [], "music": {"data": song_ + "?v=1"}}, "the sound": at(url(had)), "a song elsewhere": at("https://elsewhere.example/a.wav"), "a picture's address": at(url(had), pic), "none": drawing()}
    with app.test_request_context("/", base_url=BASE):
        gone_ = {k: describing.song_gone(v) for k, v in cases.items()}
        STORE.rides, was_ = False, STORE.rides
        try:
            elsewhere_ = describing.song_gone(at(song_))      # (a store that keeps them in a folder says so by their address, always)
        finally:
            STORE.rides = was_
    check("a song is gone where its own address is left in the drawing, and nowhere else", gone_ == {"its address": True, "one beside the pages": True, "the sound": False, "a song elsewhere": False, "a picture's address": False, "none": False} and elsewhere_ is False, json.dumps([gone_, elsewhere_]))


@part(12)
def _():
    if not PG:
        check("two at once, one from before: SQLite has one writer (the postgresql lane asks it)", True)
        return

    def meanwhile(first, second):
        """`first` done and its transaction still open; `second` begun, and a second later the first let go. What the second said, and how long it took."""
        ready, go, out = threading.Event(), threading.Event(), {}

        def holds():
            with app.test_request_context("/", base_url=BASE):
                first()
                db.session.flush()
                ready.set()
                go.wait(8)
                db.session.commit()

        def waits():
            t = time.monotonic()
            out["said"], out["took"] = second(), None
            out["took"] = round(time.monotonic() - t, 2)
        x, y = threading.Thread(target=holds), threading.Thread(target=waits)
        x.start()
        ready.wait(8)
        y.start()
        time.sleep(1)
        go.set()
        x.join(10)
        y.join(10)
        return out

    a, b, c, d = (wav("both " + x) for x in "abcd")
    pid, times, was = from_before(a), [], storage.externalise_payload
    storage.externalise_payload = lambda *a_: times.append(1) or was(*a_)
    try:
        r = meanwhile(lambda: storage.put_away(row_of(pid)), lambda: play(pid).get_json()["skribl"]["frames"][0]["music"]["data"] == url(a))
    finally:
        storage.externalise_payload = was
    check("the button comes to one in the very moment somebody plays it: they hear it, once it is done, and it is moved once", r["said"] is True and r["took"] > .7 and kept(pid)[1] == [name(a)] and name(a) in songs() and len(times) == 1, json.dumps([r, kept(pid)[1], len(times)]))
    pid = from_before(b, seen=True)
    old = sid_of(pid)
    from skribl import delete_post, replace_post
    with app.app_context():
        new = drawing()
    r = meanwhile(lambda: replace_post(old, new, author_id=juno[1]), lambda: move(pid))
    left = one("select cast(payload_json as text) from skribl_posts where public_id = ?", p=old)[0], one("select count(*) from skribl_post_media where post_id = (select id from skribl_posts where public_id = ?)", p=old)[0]
    check("its maker changes it as the button comes to it: it is left, what was let go is not written back, nor its song kept for it", r["said"] is False and r["took"] < .7 and json.loads(left[0]) == {} and left[1] == 0 and name(b) not in songs(), json.dumps([r, left[0][:60], left[1], name(b) in songs()]))
    # ...AND BETWEEN THE READING AND THE WRITING OF IT: its maker takes the song out of that very drawing just then. Its row is taken as it is read, so they come after, and what they left
    # empty stays so. (Read and not taken, what it had been was written over what they did, and its song stayed for good, held by a version nobody sees: a break of the fifth reader's, which
    # no row had seen.)
    quick = wav("between the two")
    pid = from_before(quick, seen=True)
    old, change, met = sid_of(pid), [], []

    def its_maker():
        with app.test_request_context("/", base_url=BASE):
            replace_post(old, drawing(), author_id=juno[1])
            db.session.commit()

    def as_it_is_read(conn, cur, sql, *_):
        if not change and "payload_json" in sql and sql.startswith("SELECT") and "FOR NO KEY UPDATE" in sql or not change and "payload_json" in sql and "skribl_posts.id = " in sql and reading:
            change.append(threading.Thread(target=its_maker))
            change[0].start()
            change[0].join(1)
            met.append(change[0].is_alive())
    with app.app_context():
        on = db.engine
    reading, had_ = [], storage._waiting_for_nobody
    storage._waiting_for_nobody = lambda s: reading.append(1) or had_(s)
    sa.event.listen(on, "after_cursor_execute", as_it_is_read)
    try:
        with app.test_request_context("/", base_url=BASE):
            moved_ = storage.put_away(row_of(pid))
            db.session.commit()
    finally:
        sa.event.remove(on, "after_cursor_execute", as_it_is_read)
        storage._waiting_for_nobody = had_
    change and change[0].join(10)
    left = one("select cast(payload_json as text) from skribl_posts where public_id = ?", p=old)[0], one("select count(*) from skribl_post_media where post_id = (select id from skribl_posts where public_id = ?)", p=old)[0]
    check("its maker takes the song out between the reading of it and the writing: they wait for that moment, what they left empty stays empty, and the song nobody holds is gone", moved_ is True and met == [True] and json.loads(left[0]) == {} and left[1] == 0 and name(quick) not in songs(), json.dumps([moved_, met, left[0][:60], left[1], name(quick) in songs()]))
    pid = from_before(c)
    r = meanwhile(lambda: storage.put_away(row_of(pid)), lambda: Asks(juno).ask(f"/p/{pid}/delete", {}).status_code)
    check("its maker takes it back as its song is being moved: the song, on its way out of it, goes with it", r["said"] == 200 and r["took"] > .7 and name(c) not in songs(), json.dumps([r, name(c) in songs()]))
    pid = from_before(d)
    old = sid_of(pid)
    r = meanwhile(lambda: delete_post(old, author_id=juno[1]), lambda: move(pid))
    check("...and the other way round", name(d) not in songs() and one("select count(*) from skribl_posts where public_id = ?", p=old)[0] == 0 and r["said"] is False, json.dumps([r, name(d) in songs()]))

    # ...and taken back after the button found it, and before its turn: there is no row to take, and that is no fault of anybody's.
    pid = from_before(wav("gone by its turn"))
    with app.test_request_context("/", base_url=BASE):
        found = row_of(pid)
        db.session.commit()
        went = Asks(juno).ask(f"/p/{pid}/delete", {}).status_code
        try:
            said_ = storage.put_away(found)
        except Exception as ex:  # noqa: BLE001 -- said in the row
            said_ = type(ex).__name__
        db.session.rollback()
    check("...and taken back after the button had found it and before its turn came: it is passed by, and whoever pressed is told nothing of it", went == 200 and said_ is False and name(wav("gone by its turn")) not in songs(), json.dumps([went, said_]))

    def counts(pid):
        """Somebody else's play of it, being counted from an address of their own."""
        from skribl.models import SkriblView
        db.session.add(SkriblView(post_id=row_of(pid).id, viewer_hash="somebody else", day="2027-01-01"))
    def replace_it(sid, payload):
        with app.test_request_context("/", base_url=BASE):
            made = replace_post(sid, payload, author_id=juno[1]).public_id
            db.session.commit()
            return made
    e, f = wav("counted beside"), wav("in hand")
    pid = from_before(e, seen=True)
    r = meanwhile(lambda: counts(pid), lambda: move(pid))
    check("somebody's play of it is being counted that moment: the button waits for nothing, and the song is moved", r["said"] is True and r["took"] < .7 and kept(pid)[1] == [name(e)], json.dumps([r, kept(pid)[1]]))
    pid = from_before(f, seen=True)
    from skribl.deletion import take_newest
    r = meanwhile(lambda: take_newest(row_of(pid)), lambda: move(pid))
    then = kept(pid)[1]
    move(pid)
    check("its maker has it in hand, a change on its way: the button passes it by at once and leaves the song where it is, and the next time it is moved", r["said"] is False and r["took"] < .7 and then == [] and kept(pid)[1] == [name(f)], json.dumps([r, then]))
    def somebody(sid, n=[0]):
        """A play from an address nobody has played it from."""
        n[0] += 1
        return app.test_client().get(f"/api/skribls/{sid}", base_url=BASE, environ_base={"REMOTE_ADDR": f"10.77.1.{n[0]}"}).status_code

    def plays_open(sid):
        """The same, its answer made and its transaction still open."""
        from skribl.views import count_play
        count_play(sid)
    counted = lambda: one("select views_total from skribl_posts where replaced_by is null and user_id = ? order by id desc limit 1", u=juno[1])[0]      # noqa: E731
    g, h = wav("counted and changed"), wav("changed and counted")
    with_it = lambda raw: {**drawing(lines=MINE), "frames": [dict(drawing(lines=MINE)["frames"][0], music=tune(raw))]}      # noqa: E731
    old = sid_of(from_before(g))
    r1, c1 = meanwhile(lambda: replace_post(old, with_it(g), author_id=juno[1]), lambda: somebody(old)), counted()
    old = sid_of(from_before(h))
    r2 = meanwhile(lambda: plays_open(old), lambda: len(replace_it(old, with_it(h))) > 5)
    c2 = counted()
    check("somebody plays one from before for the first time as its maker saves a change, its song in it, whichever is first: neither is refused, and the play is counted on the drawing as it is", r1["said"] == 200 and r2["said"] is True and (c1, c2) == (1, 1) and {name(g), name(h)} <= set(songs()), json.dumps([r1, c1, r2, c2]))
    had_, puts = wav("the one it had"), wav("another put in")
    pid = with_song(had_)
    old, got = sid_of(pid), {}

    def hears():
        r_ = app.test_client().get(f"/api/skribls/{old}", base_url=BASE, environ_base={"REMOTE_ADDR": "10.77.2.1"})
        got["song"] = ((r_.get_json(silent=True) or {}).get("skribl") or {"frames": [{}]})["frames"][0].get("music", {}).get("data") == url(had_)
        return r_.status_code
    r = meanwhile(lambda: replace_post(old, with_it(puts), author_id=juno[1]), hears)
    check("somebody presses Play in the moment its maker puts another song in: they hear the one it had, which nobody has by then", r["said"] == 200 and got["song"] and name(had_) not in songs() and name(puts) in songs(), json.dumps([r, got, name(had_) in songs()]))
    with app.test_request_context("/", base_url=BASE):
        patience = db.session.execute(sa.text("show lock_timeout")).scalar()
        storage.put_away(row_of(from_before(wav("patience"))))
        after = db.session.execute(sa.text("show lock_timeout")).scalar()
        db.session.commit()
    check("...and nothing else of that request is any less patient for it", patience == after, json.dumps([patience, after]))

    # A HOST'S OWN TOOL, going over every drawing there is, as somebody saves a change to one: what it read before they were done is not written over what they did.
    i = wav("gone over")
    pid = from_before(i, seen=True)
    old = sid_of(pid)
    with app.app_context():
        new = drawing()

    def goes_over():
        with app.test_request_context("/", base_url=BASE):
            return storage.backfill_media(STORE, lambda: db.session, _iter_media_items, dry_run=False)["scanned"] > 0
    r = meanwhile(lambda: replace_post(old, new, author_id=juno[1]), goes_over)
    left = one("select cast(payload_json as text) from skribl_posts where public_id = ?", p=old)[0]
    check("a host's own tool going over every drawing waits for a change being saved, and does not write the one before it back", r["said"] is True and json.loads(left) == {} and name(i) not in songs(), json.dumps([r, left[:60], name(i) in songs()]))
    # ...and one it has nothing to do for is let go of before it goes on to the next.
    with app.test_request_context("/", base_url=BASE):
        storage.backfill_media(STORE, lambda: db.session, _iter_media_items, dry_run=False)
        last_ = one("select max(id) from skribl_posts")[0]
        with OWN.connect() as c_:
            try:
                free = c_.execute("select id from skribl_posts where id = ? for update nowait", (last_,)).fetchone()[0] == last_
            except Exception as ex:  # noqa: BLE001 -- said in the row
                free = type(ex).__name__
        db.session.rollback()
    check("...and a drawing it has nothing to do for is let go of at once", free is True, json.dumps(free))

    # AN OLDER ONE THAT DOES NOT KNOW ITS OWN COLORS YET, played, and gone before they are written: read, and then its maker is quicker.
    import skribl.routes as routes

    def as_it_goes(pid, act):
        sid, was_, said = sid_of(pid), routes.inks_of, {}
        with OWN.connect() as c:
            c.execute("update skribl_posts set inks = null where public_id = ?", (sid,))

        def quicker(p):
            routes.inks_of = was_
            t = threading.Thread(target=lambda: said.update(they=act()))
            t.start()
            t.join(10)
            return was_(p)
        routes.inks_of = quicker
        try:
            r_ = app.test_client().get(f"/api/skribls/{sid}", base_url=BASE, environ_base={"REMOTE_ADDR": "10.78.0.1"})
        finally:
            routes.inks_of = was_
        return [r_.status_code, said.get("they"), (one("select inks from skribl_posts where public_id = ?", p=sid) or [None])[0]]
    plain = lambda: Asks(juno).post("/posts", {"words": "From before its colors were kept", "payload": drawing(lines=MINE)})["post"]      # noqa: E731
    x, y, z = plain(), plain(), plain()
    got = [as_it_goes(x, lambda: Asks(juno).ask(f"/p/{x}/delete", {}).status_code), as_it_goes(y, lambda: Asks(juno).ask(f"/p/{y}/studio", {}).status_code), as_it_goes(z, lambda: 200)]
    check("an older drawing that does not know its own colors yet is played in the very moment its maker takes it back, or back to their Studio: whoever pressed Play has it, and nothing has gone wrong; and where nobody does, its colors are kept", got[0] == [200, 200, None] and got[1] == [200, 200, None] and got[2][:2] == [200, 200] and bool(got[2][2]), json.dumps(got))

    # ...AND PLAYED AGAIN (it is counted once a day: this one counts nothing), while its row is in somebody's hands: what it doesn't know of itself is not waited for.
    pid = plain()
    sid = sid_of(pid)
    again_ = lambda: app.test_client().get(f"/api/skribls/{sid}", base_url=BASE, environ_base={"REMOTE_ADDR": "10.78.0.2"}).status_code      # noqa: E731
    again_()
    with OWN.connect() as c_:
        c_.execute("update skribl_posts set inks = null where public_id = ?", (sid,))
    r = meanwhile(lambda: db.session.execute(sa.text("select id from skribl_posts where public_id = :s for no key update"), {"s": sid}), again_)
    check("somebody plays an older drawing again that does not know its own colors yet, while its row is in somebody's hands: they wait for nobody, and its colors are learned another time", r["said"] == 200 and r["took"] < .7 and one("select inks from skribl_posts where public_id = ?", p=sid)[0] is None, json.dumps(r))

    # SIX PEOPLE, each changing only what is theirs, others playing from addresses of their own, some songs still inside, and the button pressed.
    people = [juno, owner] + [person(h, h.title()) for h in ("ana", "ben", "cleo", "dot")]
    raws = [wav(f"crowd {i}", 200_000) for i in range(4)]
    want, mine, stat, until = {}, {w[1]: [] for w in people}, {}, time.time() + 9
    had = set(orphans())

    def sung(k):
        d_ = drawing(lines=MINE)
        if k is not None:
            d_["frames"][0]["music"] = tune(raws[k])
        return d_
    for i in range(18):
        w = people[i % 6]
        pid = from_before(raws[i % 4], who=w, words=f"crowd {i}")
        mine[w[1]].append(pid)
        want[pid] = i % 4

    def note(what, code):
        stat[(what, code)] = stat.get((what, code), 0) + 1

    def maker(w):
        rnd, c = random.Random(w[1]), Asks(w)
        while time.time() < until:
            op, k, pool = rnd.choice(["post", "edit", "edit", "edit", "delete"]), rnd.choice([0, 1, 2, 3, None]), mine[w[1]]
            if op == "post" and len(pool) < 7:
                r_ = c.ask("/posts", {"words": "n", "payload": sung(k)})
                if r_.status_code == 200:
                    pool.append(r_.get_json()["post"])
                    want[pool[-1]] = k
            elif op == "edit":
                pid_ = rnd.choice(pool)
                r_ = c.ask(f"/p/{pid_}/edit", {"payload": sung(k)})
                if r_.status_code == 200:
                    want[pid_] = k
            elif op == "delete" and len(pool) > 2:
                pid_ = rnd.choice(pool)
                r_ = c.ask(f"/p/{pid_}/delete", {})
                if r_.status_code == 200:
                    pool.remove(pid_)
                    want.pop(pid_, None)
            else:
                continue
            note(op, r_.status_code)
            time.sleep(rnd.uniform(0, .05))

    def watcher(n):
        rnd, c, k = random.Random(n), app.test_client(), 0
        while time.time() < until:
            k += 1
            got = one("select skribl_id from social_posts where public_id = ?", p=rnd.choice(list(want)))
            if got:
                note("play", c.get(f"/api/skribls/{got[0]}", base_url=BASE, environ_base={"REMOTE_ADDR": f"10.{n}.{k % 250}.{k // 250 + 1}"}).status_code)

    def presser():
        while time.time() < until:
            note("button", Asks(owner).ask("/running/songs", {"after": 0}).status_code)
            time.sleep(.4)
    ts = [threading.Thread(target=maker, args=(w,)) for w in people] + [threading.Thread(target=watcher, args=(n,)) for n in (1, 2, 3)] + [threading.Thread(target=presser)]
    [t.start() for t in ts]
    [t.join(40) for t in ts]
    wrong = [p for p, k in want.items() if (json.loads(Asks(None).c.get(f"/api/skribls/{sid_of(p)}", base_url=BASE).data)["skribl"]["frames"][0].get("music") or {}).get("data") != (url(raws[k]) if k is not None else None)]
    refused = {f"{w} {c}": n for (w, c), n in stat.items() if c not in ((200, 302, 404) if w == "play" else (200,))}      # (a play of one that has just been changed is sent on to it)
    check("SIX PEOPLE AT IT, each changing only what is theirs, as others play and the button is pressed: nobody is refused anything, every drawing has the song its maker gave it last, and no song is left that nobody holds",
          refused == {} and wrong == [] and sorted(set(orphans()) - had) == [] and sum(n for (w, _), n in stat.items() if w in ("post", "edit", "delete")) > 40, json.dumps([{f"{w} {c}": n for (w, c), n in sorted(stat.items())}, wrong, len(set(orphans()) - had)]))


@part(13)
def _():
    from skribl import put_songs_away, songs_inside
    with app.test_request_context("/", base_url=BASE):
        put_songs_away(seconds=60, commit=db.session.commit)
        none = songs_inside()
    raws = [wav(f"older {i}") for i in range(3)]
    pids = [from_before(r) for r in (*raws, raws[0], raws[0])]
    with app.test_request_context("/", base_url=BASE):
        there = songs_inside()
        said, at, rounds = [], 0, 0
        while rounds < 20:
            rounds += 1
            got = put_songs_away(after=at, seconds=0)
            db.session.commit()
            said.append(got)
            at = got["after"]
            if not got["more"]:
                break
    keys = [kept(p)[1] for p in pids]
    check("the older ones, a few at a time: how many there are, and after each go how many are left, until there is no more", none == 0 and there == 5 and said[-1]["left"] == 0 and not said[-1]["more"] and sum(s["moved"] for s in said) == 5 and len(said) > 1, json.dumps([none, there, said]))
    check("...each where its song is, and the three that share one share it", keys == [[name(r)] for r in (*raws, raws[0], raws[0])] and all(play(p).get_json()["skribl"]["frames"][0]["music"]["data"] == url(r) for p, r in zip(pids, (*raws, raws[0], raws[0]))), json.dumps(keys))
    more, seen = [from_before(wav(f"one by one {i}")) for i in range(4)], []
    with app.test_request_context("/", base_url=BASE):
        def commit():
            db.session.commit()
            seen.append(sum(name(wav(f"one by one {i}")) in songs() for i in range(4)))      # (as somebody else sees it)
        got = put_songs_away(seconds=60, commit=commit)
    check("...each of them kept before the next is moved, so nobody is made to wait for them all", seen == [0, 1, 2, 3, 4] and got["moved"] == 4 and not got["more"] and all(kept(p)[1] for p in more), json.dumps([seen, got]))
    # WITH NOBODY'S COMMIT ONE IS MOVED, AND NO MORE; told how much of the log may stand, it goes by that; the drawings it has done with are not kept in hand, megabytes each; and a drawing that
    # names a picture kept elsewhere still has its song inside it.
    few = [from_before(wav(f"few {i}")) for i in range(3)]
    with app.test_request_context("/", base_url=BASE):
        db.session.add(SkriblPostMedia(post_id=db.session.execute(sa.select(SkriblPost.id).where(SkriblPost.public_id == sid_of(few[2]))).scalar_one(), media_key="0" * 64 + ".png"))
        db.session.commit()
        was, storage.log_standing = storage.log_standing, lambda: 1
        try:
            told_ = put_songs_away(log=0)
        finally:
            storage.log_standing = was
        alone = [songs_inside(), put_songs_away()["moved"]]
        db.session.commit()
        db.session.expunge_all()
        rest_ = put_songs_away(seconds=60, commit=db.session.commit)
        in_hand = sum(isinstance(o, SkriblPost) for o in db.session)
    check("with nobody's commit one is moved and no more; told that the log has had enough, none; none of them is kept in hand once it is done with; and one that names something else is not taken to be moved already",
          [told_["moved"], told_["rests"], told_["more"], told_["after"]] == [0, True, True, 0] and alone == [3, 1] and rest_["moved"] == 2 and in_hand == 0 and all(len(kept(p)[1]) >= 1 and "data:audio" not in kept(p)[0] for p in few), json.dumps([told_, alone, rest_, in_hand]))
    # WHOEVER MAY SEE THEM, and the version a draw-back answered, kept whole when its maker changed it since.
    at = {k: from_before(wav(k)) for k in ("public", "unlisted", "private", "withheld")}
    for k, p in at.items():
        with OWN.connect() as c:
            c.execute("update skribl_posts set visibility = ? where public_id = ?", (k, sid_of(p)))
    at["answered"] = from_before(wav("answered"))
    old = sid_of(at["answered"])
    app.config["SKRIBL_SOCIAL_TWO_HANDS"] = "1"      # (as blooby.app has it: theirs is played from the drawing it answered)
    try:
        Asks(owner).post("/posts", {"words": "", "draw_back": at["answered"], "payload": drawing(lines=MINE)})
    finally:
        app.config.pop("SKRIBL_SOCIAL_TWO_HANDS")
    Asks(juno).post(f"/p/{at['answered']}/edit", {"payload": drawing(lines=MINE)})
    earlier = lambda: one("select cast(payload_json as text) from skribl_posts where public_id = ?", p=old)[0]      # noqa: E731
    inside = "data:audio" in earlier() and sid_of(at["answered"]) != old
    with app.test_request_context("/", base_url=BASE):
        there, got, none = songs_inside(), put_songs_away(seconds=60, commit=db.session.commit), songs_inside()
    stay = [k for k, p in at.items() if "data:audio" in (earlier() if k == "answered" else kept(p)[0])]
    check("...whoever may see it: a public one, one by its link, one only its maker has, one taken down; and an earlier version, kept because somebody had drawn back on it", inside and there == 5 and got["moved"] == 5 and none == 0 and stay == [], json.dumps([inside, there, got, none, stay]))
    # PRESSED IN TWO TABS THEY TAKE TURNS, the songs' goes and the room's: the database has never two long drawings in hand for it. And whoever waits for their turn holds no connection as they do.
    import skribl.room as room
    for i in range(2):
        from_before(wav(f"turns {i}"))
    at_it, most, waits_, was = [0], [0], [], (storage.wants_rest, room.wants_rest)

    def slowly(_most=None):
        at_it[0] += 1
        most[0] = max(most[0], at_it[0])
        time.sleep(.12)
        at_it[0] -= 1
        return False

    def presses(what, **more):
        with app.test_request_context("/", base_url=BASE):
            db.session.execute(sa.text("select 1"))      # (as the page has asked who they are)
            waits_.append(what(seconds=.3, commit=db.session.commit, **more)["rests"])
    tabs = [threading.Thread(target=presses, args=(what,)) for what in (put_songs_away, put_songs_away, room.give_room_back)]
    with app.app_context():
        pool = db.engine.pool
    storage.wants_rest = room.wants_rest = slowly
    try:
        with storage._ONE:
            for t in tabs:
                t.start()
            time.sleep(.5)
            idle = [most[0], pool.checkedout()]
        for t in tabs:
            t.join(60)
    finally:
        storage.wants_rest, room.wants_rest = was
    check("...pressed in two tabs they take turns, one go at a time, and hold no connection as they wait for theirs", idle == [0, 0] and most[0] == 1 and waits_ == [False] * 3, json.dumps([idle, most, waits_]))
    kinds, STORE._kinds = STORE._kinds, ()
    try:
        with app.test_request_context("/", base_url=BASE):
            off = songs_inside(), put_songs_away()
    finally:
        STORE._kinds = kinds
    check("...and where none are put there, there is nothing to move", off == (0, {"moved": 0, "after": 0, "left": 0, "more": False, "rests": False}), json.dumps(off))


@part(14)
def _():
    from namesite import See, sync_playwright, PHONE
    import social.running as running
    moved_all()
    plain = Asks(owner).page("/running")
    pids = [from_before(wav(f"room {i % 2}", 1_000_000)) for i in range(5)]
    here = Asks(owner).page("/running")
    refused = [Asks(w).ask("/running/songs", {"after": 0}).status_code for w in (juno, None)] + [Asks(juno).c.get("/running", base_url=BASE).status_code, Asks(owner).c.post("/running/songs", json={"after": 0}, base_url=BASE).status_code] + [Asks(juno).ask("/running/songs", {"tidy": True}).status_code]
    odd = [Asks(owner).ask("/running/songs", b).status_code for b in ({"after": "x"}, {"after": True}, {"after": -1}, {"after": 2 ** 40}, {"tidy": True, "before": "x"}, {"tidy": True, "before": -1})]
    check("the Room card has a line for them while there are any, for whoever runs the site and nobody else", "data-songs=" not in plain and "running.js" not in plain and 'data-songs="5"' in here and "5 drawings each hold a copy of their own." in here and refused[0] == 404 and refused[1] in (401, 403, 404) and refused[2:] == [404, 403, 404] and odd == [400] * 6, json.dumps([refused, odd]))
    a_ = Asks(owner)
    elsewhere = [a_.c.post("/running/songs", json=b, headers={**a_.h, "Origin": o}, base_url=BASE).status_code for b in ({"after": 0}, {"tidy": True}) for o in ("https://elsewhere.example", "null")]
    check("...and not at another site's asking", elsewhere == [403] * 4 and not any(kept(p)[1] for p in pids), json.dumps(elsewhere))
    # THE DATABASE AWAY FOR A MOMENT: the site cannot read who is asking, and they have not signed out. (The page said that they had, and took its button away: the sixth cold read.)
    import social.security as security
    reads = security.read_person_row

    def away(*_a):
        raise sa.exc.OperationalError("select", {}, Exception("the database is away"))
    security.read_person_row = away
    try:
        gone_ = [(lambda r: [r.status_code, r.get_json(silent=True)])(Asks(owner).ask("/running/songs", b_)) for b_ in ({"after": 0}, {"tidy": True})]
    finally:
        security.read_person_row = reads
    check("while the database is away whoever presses it is told that, and not that they have signed out", gone_ == [[503, {"error": "resting"}]] * 2 and Asks(owner).ask("/running/songs", {"after": 2 ** 31 - 1}).status_code == 200, json.dumps(gone_))
    # GONE ON WITH FROM A PLACE, it is gone on with, however little is left by then: whether it is worth it is asked as it is begun.
    import skribl as skribl_
    gives, spares, asks_ = skribl_.give_room_back, running.spare, []
    skribl_.give_room_back = lambda **k: asks_.append(k["before"]) or dict(NOTHING, before=k["before"] or 0)
    running.spare = lambda p: 0
    try:
        on_ = [Asks(owner).post("/running/songs", {"tidy": True, "before": v})["ok"] for v in (41, None)]
    finally:
        skribl_.give_room_back, running.spare = gives, spares
    check("...and gone on with from where it was, it goes on, though there is little left to give by then", on_ == [True, True] and asks_ == [41], json.dumps([on_, asks_]))
    two = [from_before(wav(f"at one asking {i}")) for i in range(2)]
    last_ = max(one("select id from skribl_posts where public_id = ?", p=sid_of(p))[0] for p in pids)
    got = Asks(owner).post("/running/songs", {"after": last_})
    check("...and several are moved at one asking, each kept before the next", got["moved"] == 2 and not got["more"] and all(kept(p)[1] for p in two), json.dumps(got))
    [Asks(juno).ask(f"/p/{p}/delete", {}) for p in two]
    bad = planted(wav("odd kind"), lambda p: p["frames"][0]["music"].update(data=url(b"xxxxftyp3gp" + b"x" * 3000, "audio/3gpp")))
    enough, running.SPARE = running.SPARE, 3_000_000
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        s = See(b, owner, **PHONE)
        s.pg.goto(BASE + "/running")
        said = lambda: s.pg.evaluate("() => ['[data-songs-name]', '[data-songs-meta]', '[data-songs-go]'].map((q) => { const e = document.querySelector(q); return e ? e.textContent : null; })")      # noqa: E731
        whole = lambda: s.pg.evaluate("() => [document.querySelector('[data-room-whole] .key-name').textContent, [...document.querySelectorAll('.room li b')].map((e) => e.textContent)]")      # noqa: E731
        press = lambda: s.pg.evaluate("() => document.querySelector('[data-songs-go]').click()")      # noqa: E731
        rests = lambda: s.pg.wait_for_function("() => { const g = document.querySelector('[data-songs-go]'); return !g || !g.hasAttribute('aria-disabled'); }", timeout=40000)      # noqa: E731
        # ALL THAT IT SAYS, as it says it.
        s.pg.evaluate("() => { const m = document.querySelector('[data-songs-meta]'); window.SAID = []; new MutationObserver(() => SAID.push(m.textContent)).observe(m, { childList: true, characterData: true, subtree: true }); }")
        first, asked, answers = said(), [], []

        def hear(r):
            asked.append(json.loads(r.request.post_data))
            what = answers.pop(0) if answers else None
            r.continue_() if what is None else r.abort() if what == "lost" else r.fulfill(**what)
        s.pg.route("**/running/songs", hear)
        answers[:] = [{"json": {"ok": True, "moved": 2, "after": 0, "left": 6, "more": True}}, "lost"]
        press()
        rests()
        stopped = said()
        answers[:] = [{"status": 403, "json": {"error": "stale"}}]
        press()
        rests()
        old = said()
        check("pressed, it says how it goes; an answer lost on the way, that what was done stays done, and it goes on; and a page that was left open too long is to be opened again, not pressed for ever",
              first == ["Older songs", "6 drawings each hold a copy of their own.", "Keep once"] and stopped == ["It stopped partway", "What was done stays done. Nothing is lost.", "Go on"] and old == ["It stopped partway", "This page has been open too long, or you have signed out. Open it again and go on. Nothing is lost.", None], json.dumps([first, stopped, old, asked]))
        s.pg.reload()
        was = whole()
        del asked[:]
        press()
        rests()
        one_left, keys = said(), [kept(p)[1] for p in pids]
        check("one that can't be moved stays where it is, and is said; the rest are kept once, and the room they left is given back", one_left == ["1 song stayed where it was", "It plays as it did. The rest are kept once" + (", and the room they left is given back." if PG else "."), "Try again"] and all(keys) and {"tidy": True, "before": None} in asked and kept(bad)[1] == [] and play(bad).status_code == 200, json.dumps([one_left, keys, asked]))
        # THE SAME ONE, AND ROOM THAT WAS LEFT BY OTHERS MEANWHILE (moved in another tab): a page opened afresh has moved nothing itself, and gives it back all the same.
        for i in range(4):
            from_before(wav(f"meanwhile {i}", 1_000_000))
        moved_all()
        s.pg.reload()
        full, met = one("select pg_total_relation_size('skribl_posts')")[0] if PG else 0, said()
        press()
        rests()
        after_ = one("select pg_total_relation_size('skribl_posts')")[0] if PG else 0
        check("...and where the room was left by others, moved in another tab, a page opened since gives that back too, and says what is so", met[:2] == ["Older songs", "1 drawing holds a copy of its own."] and said() == ["1 song stayed where it was", "It plays as it did. Nothing is lost.", "Try again"] and (not PG or after_ < full - 3_000_000), json.dumps([met, said(), full, after_]))
        Asks(juno).ask(f"/p/{bad}/delete", {})
        more = [from_before(wav("one for all of them", 1_000_000)) for _ in range(5)]
        s.pg.reload()
        was = whole()
        press()
        rests()
        done, now = said(), whole()
        twice = Asks(owner).post("/running/songs", {"tidy": True})      # (pressed in another tab too: there is nothing to give, and nothing is written again)
        s.pg.reload()
        after = said()
        check("where every one of them can, every song is kept once, and the line is gone for good", done == ["Every song is kept once", "The room the copies took is " + ("given back." if PG else "there for new drawings."), None] and after == [None] * 3 and all(kept(p)[1] for p in more) and twice == {"ok": True, "still": 0, **NOTHING}, json.dumps([done, after, twice]))
        mb = [float(re.fullmatch(r"The database holds ([\d.]+) MB", x[0]).group(1)) for x in (was, now)]
        check("...and the card's own numbers are written again without leaving the page, the big one lower, and every line of what takes it up", (mb[1] < mb[0] if PG else mb[1] > 0) and now[1] != was[1] and len(now[1]) >= 2, json.dumps([was, now]))
        # AND THE ROOM, LATER: stopped as it was given back, or the last of the songs moved in another tab: the same line is there for as long as there is enough of it to be worth it.
        for i in range(4):
            from_before(wav(f"in another tab {i}", 1_000_000))
        moved_all()
        running.SPARE = enough
        s.pg.reload()
        quiet = said()
        running.SPARE = 3_000_000
        s.pg.reload()
        there = said()
        if PG:
            s.pg.evaluate("() => { const m = document.querySelector('[data-songs-meta]'); window.SAID = []; new MutationObserver(() => SAID.push(m.textContent)).observe(m, { childList: true, characterData: true, subtree: true }); }")
            del asked[:]
            answers[:] = [{"json": {"ok": True, "written": 3, "before": 40, "left": 9, "more": True}}, "lost"]
            press()
            rests()
            half, as_it_went = said(), s.pg.evaluate("() => SAID")
            press()
            rests()
            freed = said()
            s.pg.reload()
            check("where there is room left to give back and no song to move, the line is there for that alone; it says how far it has come; stopped, it can be pressed again, and it begins at the beginning; done, it is said, and the line is gone; and a little room is nobody's business",
                  quiet == [None] * 3 and there[0] == "Room to give back" and there[1].endswith(" that no drawing needs any longer.") and there[2] == "Give it back" and "Giving back the room no drawing needs, 25%" in as_it_went and half == ["Some room is still to give back", "What was done stays done. Nothing is lost.", "Give it back"]
                  and freed == ["The room is given back", "No drawing needed it any longer.", None] and asked[1] == {"tidy": True, "before": 40} and asked[2] == {"tidy": True, "before": None} and said() == [None] * 3, json.dumps([quiet, there, as_it_went, half, freed, asked, said()]))
            # A SMALL SITE'S: too little of it to be worth the trouble, so nothing is written again, and it is not said to be given back. The database keeps it, and new drawings fill it.
            running.SPARE = enough
            [from_before(wav(f"a small site {i}", 1_000_000)) for i in range(2)]
            s.pg.reload()
            press()
            rests()
            small = said()
            # AND WHERE SOMEBODY HAS HAD THE DATABASE OPEN SINCE BEFORE, it can't be had just then: that is what it says, and the button stays.
            running.SPARE = 3_000_000
            [from_before(wav(f"had open {i}", 1_000_000)) for i in range(4)]
            with OWN.connect() as c:
                c.execute("begin")
                c.execute("select txid_current()").fetchone()
                moved_all()
                s.pg.reload()
                press()
                rests()
                in_use = said()
                c.execute("rollback")
            press()
            rests()
            with app.test_request_context("/", base_url=BASE):
                quarter = [running.spare([{"what": "empty", "bytes": 21_000_000, "to_give": g}, {"what": "drawings", "bytes": d}]) for g, d in ((21_000_000, 40_000_000), (21_000_000, 100_000_000), (0, 40_000_000))]
            check("a little room is said to be there for new drawings, not given back; what can't be had just then is said, and its button stays until it is; and a quarter of a big table is what a table in use always has", small == ["Every song is kept once", "The room the copies took is there for new drawings.", None]
                  and in_use == ["Some room is still to give back", "The database had it in use just now. Nothing is lost: try again later.", "Give it back"] and said() == ["The room is given back", "No drawing needed it any longer.", None] and quarter == [21_000_000, 0, 0], json.dumps([small, in_use, said(), quarter]))
            # HOW OFTEN IT ASKS: where there is still a good deal to give and nobody in the way, three times at the most, and it says that is as much as there is; where
            # something has been open since before, once and no more, since every go would add to the table; and the next press begins that count again.
            [from_before(wav(f"asks {i}", 1_000_000)) for i in range(4)]
            moved_all()
            s.pg.reload()
            go_ = {"ok": True, "written": 1, "before": 0, "left": 0, "more": False, "still": 50_000_000}
            turns = []
            for waits_ in (False, True, False):
                del asked[:]
                answers[:] = [{"json": dict(go_, waits=waits_)} for _ in range(5)]
                press()
                rests()
                turns.append([len(asked), said()[1], said()[2]])
            answers[:] = []
            less_, more_ = "That is as much as it could give just now. Nothing is lost: try again later.", "The database had it in use just now. Nothing is lost: try again later."
            check("where a good deal is still to give it is asked for three times at the most, and it says that is as much as there is, and not that the database had it; where something has been open since before, once; and a press begins again", turns == [[3, less_, "Give it back"], [1, more_, "Give it back"], [3, less_, "Give it back"]], json.dumps(turns))
        else:
            check("SQLite's empty room is anybody's, a song's too: there is nothing to give back, and no line for it", quiet == there == [None] * 3, json.dumps([quiet, there]))
        s.close()
        b.close()
    running.SPARE = enough


@part(14)
def _():
    """WHAT THE PAGE SAYS TO ANSWERS THAT ARE MADE UP: resting, and going on by itself; and where songs stayed behind."""
    from namesite import See, sync_playwright, PHONE
    import social.running as running
    moved_all()
    left_ = from_before(wav("for the line to be there"))
    REST = "Resting for up to ten minutes, so as not to fill the disk. Leave this page open: it goes on by itself."
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        s = See(b, owner, **PHONE)
        pg, asked, answers = s.pg, [], []
        pg.clock.install()

        def hear(r):
            asked.append({k: v for k, v in json.loads(r.request.post_data).items()})
            r.fulfill(json={"ok": True, **answers.pop(0)}) if answers else r.abort()
        pg.route("**/running/songs", hear)

        def opened():
            pg.goto(BASE + "/running")
            pg.evaluate("() => { window.SAID = []; window.BUTTON = []; for (const [q, l] of [['meta', SAID], ['go', BUTTON]]) { const e = document.querySelector('[data-songs-' + q + ']'); new MutationObserver(() => l[l.length - 1] !== e.textContent || l === SAID ? l.push(e.textContent) : 0).observe(e, { childList: true, characterData: true, subtree: true }); }"
                        " window.SHOWN = []; const was = window.fetch; window.fetch = (...a) => { SHOWN.push(document.querySelector('[data-songs-go]').textContent); return was(...a); }; }")      # (and what the button says as each is asked)
            del asked[:]
        said = lambda: pg.evaluate("() => ['[data-songs-name]', '[data-songs-meta]', '[data-songs-go]'].map((q) => { const e = document.querySelector(q); return e ? e.textContent : null; })")      # noqa: E731
        press = lambda: pg.evaluate("() => document.querySelector('[data-songs-go]').click()")      # noqa: E731
        rests = lambda: pg.wait_for_function("() => { const g = document.querySelector('[data-songs-go]'); return !g || !g.hasAttribute('aria-disabled'); }", timeout=20000)      # noqa: E731

        def heard(n):
            """So many askings, and the answer to the last of them, that it rests, said (and a moment more, for one that comes too soon)."""
            for _ in range(500):
                if len(asked) >= n and said()[1] == REST:
                    break
                pg.wait_for_timeout(20)
            pg.wait_for_timeout(80)
            return [len(asked), *said()]
        song_ = lambda **k: {"moved": 0, "after": 0, "left": 0, "more": False, "rests": False, **k}      # noqa: E731
        room_ = lambda **k: {"written": 0, "before": 0, "left": 0, "more": False, "waits": False, "rests": False, "still": 0, **k}      # noqa: E731
        opened()
        answers[:] = [song_(moved=2, after=5, left=4, more=True, rests=True), song_(after=5, left=4, more=True, rests=True), song_(moved=1, after=7, left=3, more=True), song_(moved=3, after=9),
                      room_(before=None, left=9, more=True, rests=True), room_(written=4, before=6, left=5, more=True), room_(written=2, before=4, left=3, more=True, rests=True), room_(written=2, before=2, left=1, more=True), room_(written=1, before=1)]
        aloud = pg.evaluate("() => { const go = document.querySelector('[data-songs-go]'); go.click(); go.click(); return document.querySelector('[data-songs] .key-body').getAttribute('role'); }")      # (pressed twice at once it is one press)
        went = [heard(1)]
        pg.clock.run_for(9_000)
        went.append(heard(1))      # (ten seconds, and no sooner)
        pg.clock.run_for(1_100)
        went.append(heard(2))
        pg.clock.run_for(10_100)
        went.append(heard(5))      # (the rest of the songs one after the other, and then the room's first asking)
        pg.clock.run_for(10_100)
        went.append(heard(7))
        pg.clock.run_for(10_100)
        rests()
        went.append([len(asked), *said()])
        spoke, button, shown = pg.evaluate("() => [SAID, BUTTON, SHOWN.slice(0, 9)]")
        check("where it rests it says so and why, asks again in ten seconds and no sooner, from where it was, says nothing anew meanwhile, and goes on by itself, as it moves them and as it gives the room back; pressed twice at once it is one press; and what it says is said aloud",
              aloud == "status" and went == [[1, "Moved 2, 4 to go", REST, "Resting\u2026"]] * 2 + [[2, "Moved 2, 4 to go", REST, "Resting\u2026"], [5, "Every song is kept once", REST, "Resting\u2026"], [7, "Every song is kept once", REST, "Resting\u2026"], [9, "Every song is kept once", "The room the copies took is given back.", None]]
              and asked == [{"after": 0}, {"after": 5}, {"after": 5}, {"after": 7}, {"tidy": True, "before": None}, {"tidy": True, "before": None}, {"tidy": True, "before": 6}, {"tidy": True, "before": 4}, {"tidy": True, "before": 2}]
              and spoke == ["Stay on this page.", REST, "Stay on this page.", "Giving back the room the copies took\u2026", REST, "Giving back the room the copies took, 44%", REST, "Giving back the room the copies took, 89%", "The room the copies took is given back."]
              and button == ["Moving\u2026", *["Resting\u2026", "Moving\u2026"] * 3]
              and shown == [w + "\u2026" for w in ("Moving", "Resting", "Resting", "Moving", "Moving", "Resting", "Moving", "Resting", "Moving")], json.dumps([went, asked, spoke, button, shown]))
        # THE ROOM ALONE, no song to move: the same, in its own words.
        stats, M = running.stats, 1_000_000
        running.stats = lambda: dict(stats(), songs=0, spare=57 * M)
        try:
            opened()
            met = said()
            answers[:] = [room_(before=None, left=9, more=True, rests=True), room_(written=4, before=6, left=5, more=True), room_(written=5, before=1)]
            press()
            heard(1)
            pg.clock.run_for(10_100)
            rests()
            alone = [met, said(), *pg.evaluate("() => [SAID, BUTTON]")]
        finally:
            running.stats = stats
        check("...and where there is only room to give back, that is what it says it is doing, before it rests and after",
              alone == [["Room to give back", "54 MB that no drawing needs any longer.", "Give it back"], ["The room is given back", "No drawing needed it any longer.", None],
                        ["Giving back the room no drawing needs\u2026", REST, "Giving back the room no drawing needs, 44%", "No drawing needed it any longer."], ["Giving it back\u2026", "Resting\u2026", "Giving it back\u2026"]], json.dumps(alone))
        far = []
        on_its_way = []
        # THE FIRST THING IT SAYS, before any answer; and that the numbers could not be read again changes nothing of what was done.
        opened()
        pg.route("**/running/songs", lambda r: on_its_way.append(r))
        press()
        first_ = [said()]
        [r.abort() for r in on_its_way]      # (let go of unanswered, they would go on to the site)
        rests()
        pg.unroute("**/running/songs")
        pg.route("**/running/songs", hear)
        opened()
        pg.route(BASE + "/running", lambda r: r.abort() if r.request.resource_type == "fetch" else r.continue_())
        answers[:] = [song_(moved=3, after=9), room_(written=5, before=1)]
        press()
        rests()
        first_.append(said())
        pg.unroute(BASE + "/running")
        # EVERY SONG MOVED, AND THE ROOM NOT TO BE HAD, or its answer lost: from then on it is the room's button, and asks for that and no song.
        for room__ in ([room_(written=1, still=50_000_000)] * 3, []):
            opened()
            answers[:] = [song_(moved=3, after=9)] + room__
            press()
            rests()
            was_, n_ = said(), len(asked)
            answers[:] = [room_(written=1)]
            press()
            rests()
            first_.append([was_, asked[n_:], said()])
        for songs_, room__ in (([song_(moved=3, after=9)], [room_(written=5, before=4, left=3, more=True), room_()]),      # (the last go wrote none, and the ones before it did)
                               ([song_(moved=3, after=9, left=1)], [room_()]),
                               ([song_(moved=3, after=9, left=1)], [room_(written=1, still=50_000_000)] * 3),
                               ([song_(moved=3, after=9, left=2)], [room_(written=1, still=50_000_000, waits=True)])):
            opened()
            answers[:] = songs_ + room__
            press()
            rests()
            far.append(said())
        # NOTHING WAS GIVEN BACK, and it is not said to be: the songs had been moved since the page was opened, and what they left is too little; or another tab has given it back.
        for songs_, room__, alone in (([song_()], [room_()], False), ([], [room_()], True)):
            running.stats = (lambda: dict(stats(), songs=0, spare=57 * M)) if alone else stats
            try:
                opened()
                answers[:] = songs_ + room__
                press()
                rests()
                far.append(said())
            finally:
                running.stats = stats
        # STOPPED, AND GONE ON WITH FROM WHERE IT WAS; done, and pressed again, FROM THE BEGINNING; and how often it asks for the room begins again at each press, a stop in the middle of it too.
        opened()
        answers[:] = [song_(moved=1, after=5, left=2, more=True)]      # (and then no answer is to be had)
        press()
        rests()
        on = [said()]
        answers[:] = [song_(moved=1, after=8, left=1), room_(written=1, still=50_000_000)]
        press()
        rests()
        on.append(said())
        answers[:] = [song_(after=8, left=1)] + [room_(written=1, still=50_000_000)] * 4
        press()
        rests()
        on.append(said())
        places = [dict(a) for a in asked]
        # A PAGE TOO OLD TO GO ON FROM, whatever the site says of it; and one the site could not answer just then, to be pressed again.
        answered = {}
        pg.route("**/running/songs", lambda r: r.fulfill(status=st, json={"error": "x"}))      # (of one argument: a second is the request)
        for st in (400, 401, 403, 404, 429, 500, 503):
            opened()
            press()
            rests()
            answered[st] = said()[1:]
        later_ = " Nothing is lost: try again later."
        check("the room is said to be given back where any of it was, though the last go wrote nothing; and where songs stayed behind it is said of each what is so: nothing was written for the room, or as much as it could give, or the database had it",
              far == [["Every song is kept once", "The room the copies took is given back.", None], ["1 song stayed where it was", "It plays as it did. The rest are kept once.", "Try again"],
                      ["1 song stayed where it was", "It plays as it did. That is as much room as it could give just now." + later_, "Try again"], ["2 songs stayed where they were", "They play as they did. The database had the room in use just now." + later_, "Try again"],
                      ["Every song is kept once", "The room the copies took is there for new drawings.", None], ["There is none left to give back", "It was given back already, or new drawings have it.", None]], json.dumps(far))
        kept_, room_s = ["Every song is kept once", "The room the copies took is given back.", None], "Some room is still to give back"
        check("pressed, it says that it is moving them before it has any answer; done, it says so though its numbers could not be read again; and with every song moved and the room not to be had just then, or no answer to be had, it is the room's button from then on, and asks for that",
              first_ == [["Moving them", "Stay on this page.", "Moving\u2026"], kept_, [[room_s, "That is as much as it could give just now." + later_, "Give it back"], [{"tidy": True, "before": None}], kept_], [[room_s, "What was done stays done. Nothing is lost.", "Give it back"], [{"tidy": True, "before": None}], kept_]], json.dumps(first_))
        stays_ = ["1 song stayed where it was", "It plays as it did. That is as much room as it could give just now." + later_, "Try again"]
        half_ = ["1 song stayed where it was", "What was done stays done. Nothing is lost.", "Try again"]
        check("stopped, it goes on from where it was; done, and pressed again, from the beginning; and for the room it asks three times at every press, one that stopped in the middle of them too",
              on == [["It stopped partway", "What was done stays done. Nothing is lost.", "Go on"], half_, stays_]
              and places == [{"after": 0}, {"after": 5}, {"after": 5}, {"tidy": True, "before": None}, {"tidy": True, "before": None}, {"after": 0}] + [{"tidy": True, "before": None}] * 3, json.dumps([on, places]))
        old_ = ["This page has been open too long, or you have signed out. Open it again and go on. Nothing is lost.", None]
        check("where the site will not have this page any more, it is to be opened again; where it could not answer just then, it is pressed again", answered == {401: old_, 403: old_, 404: old_, **{st: ["What was done stays done. Nothing is lost.", "Go on"] for st in (400, 429, 500, 503)}}, json.dumps(answered))
        s.close()
        b.close()
    with app.test_request_context("/", base_url=BASE):
        worth = [running.spare([{"what": "empty", "bytes": 30_000_000, "to_give": g}, {"what": "drawings", "bytes": d}]) for g, d in ((20_000_000, 80_000_000), (19_999_999, 0), (20_000_000, 80_000_004))]
    check("the line is there for twenty megabytes and more, and a quarter of what the drawings take", worth == [20_000_000, 0, 0], json.dumps(worth))
    # HOW LONG AT A TIME, where a host says nothing of it: a couple of seconds, so nobody is held, and an asking never runs into a host's own patience with a page.
    import inspect
    import skribl.room as room
    from skribl import give_room_back, put_songs_away, room_taken
    goes_ = [inspect.signature(f).parameters["seconds"].default for f in (put_songs_away, give_room_back)]
    # AND WHERE THE DATABASE WILL NOT SAY WHAT TAKES UP THE ROOM, the page has its one line, and the rest of its own request goes on.
    tables, room._tables = room._tables, lambda s, d: s.execute(sa.text("select no_such_column from skribl_posts"))
    try:
        with app.test_request_context("/", base_url=BASE):
            none_, then_ = room_taken(), db.session.execute(sa.text("select 7")).scalar()
    finally:
        room._tables = tables
    check("each asking is a couple of seconds; and where the database will not say what takes up the room, none of it is said and the page goes on", goes_ == [2.0, 2.0] and none_ == [] and then_ == 7, json.dumps([goes_, none_, then_]))
    Asks(juno).ask(f"/p/{left_}/delete", {})


@part(15)
def _():
    import skribl.room as room
    from skribl import give_room_back
    if not PG:
        with app.test_request_context("/", base_url=BASE):
            got = give_room_back(commit=db.session.commit)
        check("SQLite: nothing to give back, since what is empty is anybody's (the postgresql lane asks the rest)", got == NOTHING, json.dumps(got))
        return
    moved_all()
    noise = lambda n, seed: base64.b64encode(random.Random(seed).randbytes(n)).decode()      # noqa: E731
    for i in range(10):
        from_before(wav(f"in among them {i % 3}", 700_000), words=f"with {i}")
        planted(wav(f"small {i}", 2_000), lambda p, i=i: p.update(kept={"as": noise(500_000, i)}, music=None) or p["frames"][0].update(music=None))
    moved_all()
    table = lambda: one("select pg_total_relation_size('skribl_posts')")[0]      # noqa: E731
    letters = lambda: {r[0]: r[1:] for r in rows("select public_id, md5(cast(payload_json as text)), user_id, title, visibility, inks, views_total from skribl_posts")}      # noqa: E731
    node = lambda: one("select pg_relation_filenode('skribl_posts'), (select pg_relation_filenode(reltoastrelid) from pg_class where oid = 'skribl_posts'::regclass)")      # noqa: E731
    before, was, file_ = letters(), table(), node()
    with app.app_context():
        empty = next((p["bytes"] for p in room_taken() if p["what"] == "empty"), 0)
    stop, waits_ = threading.Event(), []

    def looks():      # somebody reading one after another, and somebody else putting their name to one
        ids, rnd = list(before), random.Random(3)
        with OWN.connect() as c:
            while not stop.is_set():
                for sql in ("select length(cast(payload_json as text)) from skribl_posts where public_id = ?", "update skribl_posts set title = title where public_id = ?"):
                    t = time.monotonic()
                    c.execute(sql, (rnd.choice(ids),))
                    getattr(c, "commit", lambda: None)()
                    waits_.append(time.monotonic() - t)
                time.sleep(.004)
    # ONE DRAWING IN SOMEBODY'S HANDS is not waited for. (And let go of again: for as long as anybody anywhere has something open, nothing let go of since is room yet.)
    mine, held, let_go = from_before(wav("in hand", 2_000)), threading.Event(), threading.Event()
    moved_all()
    before[sid_of(mine)] = letters()[sid_of(mine)]
    top = one("select id from skribl_posts where public_id = ?", p=sid_of(mine))[0]

    def holds():
        with app.app_context():
            db.session.execute(sa.select(SkriblPost.id).where(SkriblPost.id == top).with_for_update()).all()
            held.set()
            let_go.wait(20)
            db.session.rollback()
    t = threading.Thread(target=holds)
    t.start()
    held.wait(5)
    t0 = time.monotonic()
    with app.test_request_context("/", base_url=BASE):
        passed = give_room_back(before=top + 1, seconds=0, commit=db.session.commit)
    passed = [passed["written"], passed["before"] == top, round(time.monotonic() - t0, 2)]
    let_go.set()
    t.join(10)
    ts = [threading.Thread(target=looks)]
    [t.start() for t in ts]
    said, at, t0 = [], None, time.monotonic()
    with app.test_request_context("/", base_url=BASE):
        alone = give_room_back()      # (with nobody's commit: one, and no more)
        db.session.rollback()
        while len(said) < 400:
            got = give_room_back(before=at, seconds=.05, commit=db.session.commit)
            said.append(got)
            at = got["before"]
            if not got["more"]:
                # (Another suite's own transaction, in another database on the same server, holds back what a sweep may take: then it says so, and is asked again, as the page is.)
                if not got["waits"] or time.monotonic() - t0 > 60:
                    break
                at = None
                del said[:]
                time.sleep(.5)
        patience = db.session.execute(sa.text("show lock_timeout")).scalar()
    took = time.monotonic() - t0
    stop.set()
    [t.join(10) for t in ts]
    now, gone = table(), letters()
    check("the room the songs left is given back to the disk: what the drawings take is within a quarter of what they hold, and it had been twice that", now < was - .7 * empty and empty > 4_000_000, json.dumps([was, now, empty]))
    check("...a few at a time, each asked from where the last left off, until there is no more", len(said) > 2 and all(x["written"] >= 1 for x in said[:-1]) and [x["left"] for x in said] == sorted((x["left"] for x in said), reverse=True) and said[-1]["left"] == 0 and all(x["left"] == len(before) - sum(y["written"] for y in said[:k + 1]) for k, x in enumerate(said[:-1])) and 5 < sum(x["written"] for x in said) <= len(before) and alone["written"] == 1 and alone["more"], json.dumps([len(said), said[0], said[-1], alone, len(before)]))
    check("...EVERY DRAWING THE SAME TO THE LETTER, and all else of each", gone == before, json.dumps([len(gone), [k for k in before if gone.get(k) != before[k]][:4]]))
    check("...and nobody made to wait: somebody reading, somebody saving, never for a third of a second; one in somebody's hands is left to them, and not waited for; and the table was never written anew, which shuts everybody out", max(waits_) < .33 and len(waits_) > 40 and node() == file_ and passed[:2] == [1, True] and passed[2] < 3, json.dumps([round(max(waits_), 3), len(waits_), node() == file_, passed, round(took, 1)]))
    check("...and whoever has that connection next is as patient as ever", patience == "0", patience)
    # ALL IN ONE GO, as a quick database does it: what is let go of is made room again as it goes, or the last of them would stand at the end and hold it there.
    for i in range(60):
        from_before(wav(f"in one go {i % 2}", 300_000 if i % 4 == 0 else 2_000), words=f"one go {i}")
    moved_all()
    full = table()
    kept_, swept = [], []
    tells = lambda conn, cur, sql, *_: swept.append(sql) if "VACUUM" in sql else None      # noqa: E731
    with app.test_request_context("/", base_url=BASE):
        sa.event.listen(db.engine, "before_cursor_execute", tells)
        once = give_room_back(seconds=60, commit=lambda: (kept_.append(1), db.session.commit()))
        sa.event.remove(db.engine, "before_cursor_execute", tells)
    with app.app_context():
        still = next((p["bytes"] for p in room_taken() if p["what"] == "empty"), 0)
    full_then, went_to = full, table()
    check("...each of them kept before the next, or whoever saves one would wait for all; and every sweep takes the dead pieces' names out too, or the end of the file is often not cut off", len(kept_) > once["written"] and len(swept) > 2 and all("INDEX_CLEANUP ON" in q for q in swept), json.dumps([len(kept_), once["written"], swept[:2], len(swept)]))
    # ONE IN SOMEBODY'S HANDS FOR A MOMENT (a play counting itself) AS ITS TURN COMES, and it is the last in the file: passed over, it would hold all the room under it. It is come back to.
    for i in range(12):
        from_before(wav(f"under it {i}", 500_000), words=f"under {i}")
    last = planted(wav("the last one", 2_000), lambda p: p.update(kept={"as": noise(700_000, 99)}, music=None) or p["frames"][0].update(music=None))
    moved_all()
    last_id = one("select id from skribl_posts where public_id = ?", p=sid_of(last))[0]
    came, got_it = threading.Event(), threading.Event()

    def a_play():
        with app.app_context():
            db.session.execute(sa.select(SkriblPost.id).where(SkriblPost.id == last_id).with_for_update(key_share=True)).all()
            got_it.set()
            came.wait(20)
            db.session.rollback()

    def its_turn(conn, cur, sql, params, *_):      # (and it is over before the next is written: for as long as it lasts nothing let go of is room, and all of these are written in a tenth of a second)
        if "SKIP LOCKED" in sql and last_id in (params.values() if isinstance(params, dict) else params) and not came.is_set():
            came.set()
            t.join(5)
    t = threading.Thread(target=a_play)
    t.start()
    got_it.wait(5)
    full = table()
    with app.test_request_context("/", base_url=BASE):
        sa.event.listen(db.engine, "after_cursor_execute", its_turn)
        for _ in range(60):      # (held back by another suite's transaction on the same server, it says so, and is asked again)
            back = give_room_back(seconds=60, commit=db.session.commit)
            if not back["waits"]:
                break
            time.sleep(.5)
        sa.event.remove(db.engine, "after_cursor_execute", its_turn)
    t.join(10)
    check("one in somebody's hands for a moment as its turn comes is come back to, or it would hold all the room under it", came.is_set() and not back["waits"] and table() < full - 4_000_000, json.dumps([full, table(), back]))
    # NOTHING TO GIVE: nothing is written, or the table would be the larger for it.
    spare_, room._spare = room._spare, lambda _s: (500_000, 11_000_000, 0)
    size = table()
    with app.test_request_context("/", base_url=BASE):
        none = give_room_back(seconds=60, commit=db.session.commit)
        then_size = table()
        it = iter([(1_000_000, 11_000_000, 0)] + [(0, 11_000_000, 0)] * 400)
        room._spare = lambda _s: next(it)
        less = give_room_back(seconds=60, commit=db.session.commit)
    room._spare = spare_
    # ONE DRAWING LARGER THAN ALL THE ROOM UNDER IT has nowhere to go but the end again, where it holds that room: it is not asked for, and there is no line for it.
    # (20.9 MB of a drawing over 31 MB of room, and every press wrote hundreds of drawings again and said the database had it in use: the third cold read.)
    [from_before(wav(f"under a big one {i}", 900_000)) for i in range(3)]
    big = planted(wav("a big one", 2_000), lambda p: p.update(kept={"as": noise(6_000_000, 7)}, music=None) or p["frames"][0].update(music=None))
    with app.test_request_context("/", base_url=BASE):
        give_room_back(seconds=60, commit=db.session.commit)
        moved_all()
        room._sweep()
        db.session.commit()
        was_ = table()
        under = next((p for p in room_taken() if p["what"] == "empty"), {})
        db.session.commit()
        held_by = give_room_back(seconds=60, commit=db.session.commit)
    check("one drawing larger than all the room there is under it: none of that can go back, which is said (\"to_give\"), and nothing is written again for it", under["bytes"] > 1_500_000 and under["to_give"] == 0 and held_by == NOTHING and table() <= was_, json.dumps([under, held_by, was_, table()]))
    Asks(juno).ask(f"/p/{big}/delete", {})
    with app.app_context():
        for _ in range(3):
            give_room_back(seconds=60, commit=db.session.commit)
    # SOMETHING OPEN SINCE BEFORE (a hand on the database). Where the songs were moved past it, nothing at all is written; where there was nothing to find it out by, a megabyte and
    # one drawing at the most, and not sixteen; pressed again, the same; and let go of, it is all given back.
    for i in range(40):
        from_before(wav(f"past it {i % 2}", 300_000 if i % 5 == 0 else 2_000), words=f"past {i}")
    [planted(wav(f"small past {i}", 2_000), lambda p, i=i: p.update(kept={"as": noise(400_000, 50 + i)}, music=None) or p["frames"][0].update(music=None)) for i in range(20)]
    with OWN.connect() as c:
        c.execute("begin")
        c.execute("select txid_current()").fetchone()
        moved_all()
        sizes = [table()]
        with app.test_request_context("/", base_url=BASE):
            past = []
            for _ in range(3):
                past.append(give_room_back(seconds=60, commit=db.session.commit))
                sizes.append(table())
        c.execute("rollback")
    with app.test_request_context("/", base_url=BASE):
        room._sweep()
        db.session.commit()
    with OWN.connect() as c:
        c.execute("begin")
        c.execute("select txid_current()").fetchone()
        spare_, room._spare = room._spare, lambda _s: (200_000_000, 11_000_000, 0)      # (a great deal of room, as a real site's songs leave, where a go may write sixteen megabytes before it is swept)
        with app.test_request_context("/", base_url=BASE):
            first_ = give_room_back(seconds=60, commit=db.session.commit)
        room._spare = spare_
        c.execute("rollback")
    with app.test_request_context("/", base_url=BASE):
        let = [give_room_back(seconds=60, commit=db.session.commit) for _ in range(3)][-1]
    check("with something open since before: where songs were moved past it nothing at all is written, at any press; where there was nothing to find it out by, a megabyte and a drawing and no more; and let go of, it is all to be had", [x["written"] for x in past] == [0, 0, 0] and all(x["waits"] for x in past) and sizes[-1] <= sizes[0]
          and first_["waits"] and 1 <= first_["written"] <= 4 and not let["waits"] and table() < sizes[0], json.dumps([past, sizes, first_, let, table()]))
    # SOMETHING ELSE HAS THE TABLE'S CARE (somebody's own VACUUM, an index being made): nothing let go of would be room, so nothing is written, and it is said.
    with OWN.connect() as c:
        c.execute("begin")
        c.execute("lock table skribl_posts in share update exclusive mode")
        t0 = time.monotonic()
        with app.test_request_context("/", base_url=BASE):
            shut = give_room_back(seconds=60, commit=db.session.commit)
        shut_for = time.monotonic() - t0
        c.execute("rollback")
    check("...and as soon as it is as near as it comes, it is done: the rest stay where they are", 0 < less["written"] < len(rows("select 1 from skribl_posts")) - 20 and not less["more"] and less["left"] == 0, json.dumps([less, len(rows("select 1 from skribl_posts"))]))
    check("where there is nothing to give, nothing is written again; and where something else has the table in its care, it gives way after its five seconds, writes nothing and says so", none == NOTHING and then_size <= size and shut == dict(none, waits=True) and 4 < shut_for < 9, json.dumps([none, size, then_size, shut, round(shut_for, 1)]))
    # A HOST'S OWN PATIENCE, set as each of its connections is made, is what it was; and one connection is all that asking for the songs' table takes.
    def patient(c, _):
        cur = c.cursor()
        cur.execute("set lock_timeout = '3s'")
        cur.close()
        c.commit()
    with app.app_context():
        sa.event.listen(db.engine, "connect", patient)
        db.engine.dispose()
        room._sweep()
        cs = [db.engine.connect() for _ in range(3)]
        has = {c.execute(sa.text("show lock_timeout")).scalar() for c in cs}
        [c.close() for c in cs]
        sa.event.remove(db.engine, "connect", patient)
        db.engine.dispose()
        from sqlalchemy.orm import Session
        tiny = sa.create_engine(db.engine.url, pool_size=1, max_overflow=0, pool_timeout=1)
        with Session(tiny) as only:
            only.execute(sa.text("select 1"))
            was_, storage._session = storage._session, lambda: only
            t0 = time.monotonic()
            try:
                there = storage.songs_ready()
            finally:
                storage._session = was_
            asked_for = time.monotonic() - t0
        tiny.dispose()
    check("a host's own patience is what it was on every connection it has; and one that has a single connection is told at once that the songs' table is there", has == {"3s"} and there is True and asked_for < .8, json.dumps([sorted(has), there, round(asked_for, 2)]))
    # WHAT A PLAY LEARNS OF AN OLDER DRAWING waits for nobody, and spoils nothing of what else the request has done.
    held, let_go = threading.Event(), threading.Event()
    top = last_id
    t = threading.Thread(target=holds)
    t.start()
    held.wait(5)
    with app.test_request_context("/", base_url=BASE):
        post = db.session.get(SkriblPost, last_id)
        db.session.execute(sa.text("create temp table noted (n int) on commit preserve rows"))
        db.session.execute(sa.text("insert into noted values (7)"))
        t0 = time.monotonic()
        wrote_ = storage.learned(post, {"title": post.title})
        quick = time.monotonic() - t0
        kept_too = db.session.execute(sa.text("select n from noted")).scalar()
        as_ever = db.session.execute(sa.text("show lock_timeout")).scalar()
        let_go.set()
        t.join(10)
        then_ = storage.learned(post, {"title": post.title})
        db.session.rollback()
    check("what a play learns of a drawing somebody has is left for another time, at once, and what else that request did stands; let go of, it is written", wrote_ is False and quick < .6 and kept_too == 7 and as_ever == "0" and then_ is True, json.dumps([wrote_, round(quick, 2), kept_too, as_ever, then_]))
    check("...and in one go the same, and no further than it helps", once["written"] <= len(before) + 60 and not once["more"] and went_to < full_then - 3_000_000 and still < .25 * went_to, json.dumps([once, full_then, went_to, still, len(rows("select 1 from skribl_posts"))]))
    # SOMEBODY HAS HAD SOMETHING OPEN SINCE BEFORE THE SONGS WERE MOVED (a backup being taken): nothing let go of since is room yet, and every drawing written again would be more and not less.
    for i in range(10):
        from_before(wav(f"since before {i}", 900_000), words=f"since {i}")
    opened, closed = threading.Event(), threading.Event()

    def backup():
        with app.app_context():
            db.session.execute(sa.text("select txid_current()")).scalar()
            opened.set()
            closed.wait(60)
            db.session.rollback()
    t = threading.Thread(target=backup)
    t.start()
    opened.wait(5)
    moved_all()
    full, goes, at = table(), [], None

    def passes():
        """One whole pass, as the page asks for it."""
        done_, at_ = [], None
        with app.test_request_context("/", base_url=BASE):
            while len(done_) < 200:
                done_.append(give_room_back(before=at_, seconds=.05, commit=db.session.commit))
                at_ = done_[-1]["before"]
                if not done_[-1]["more"]:
                    return done_
    goes = passes()
    grew = table() - full
    closed.set()
    t.join(10)
    then = passes()
    check("...where somebody has had something open since before, it is seen after one go, and said: the table is not written again and again, larger each time; and once they are done, it is given back", goes[-1]["waits"] is True and len(goes) < 5 and grew < 6_000_000 and not then[-1]["waits"] and table() < full - 6_000_000, json.dumps([len(goes), goes[-1], grew, len(then), then[-1], full, table()]))
    check("how much is said to be empty is what comes back, near enough, and not the drawings themselves", .7 * (was - now) < empty < 1.35 * (was - now), json.dumps([empty, was - now]))


@part(16)
def _():
    import tracemalloc
    from skribl import describing
    reads = []

    class Kept:
        rides = True

        def read(self, key):
            reads.append(key)
            return bytes(4_000_000), "audio/mpeg"
    was = describing._installed_media_store, describing.installed_store
    describing._installed_media_store = describing.installed_store = Kept
    try:
        at_ = "/media/" + "a" * 64 + ".mp3"
        tracemalloc.start()
        out = describing.with_songs({"music": {"data": at_}, "frames": [{"music": {"data": at_}}]})
        most = tracemalloc.get_traced_memory()[1]
        tracemalloc.stop()
    finally:
        describing._installed_media_store, describing.installed_store = was
    a, b_ = out["music"]["data"], out["frames"][0]["music"]["data"]
    gone = "/media/" + "b" * 64 + ".mp3"
    Kept.read = lambda self, key: None if key.startswith("b") else (b"the other", "audio/mpeg")
    describing._installed_media_store = describing.installed_store = Kept
    try:
        other = describing.with_songs({"music": {"data": at_}, "frames": [{"music": {"data": gone}}, {"music": {"data": at_}}]})
    finally:
        describing._installed_media_store, describing.installed_store = was
    check("and where one song of a drawing is gone, the others are put back all the same", [other["frames"][0]["music"]["data"], other["frames"][1]["music"]["data"], other["music"]["data"]] == [gone] + [url(b"the other", "audio/mpeg")] * 2, json.dumps(other))
    with app.test_request_context("/", base_url=BASE):
        db.session.execute(sa.text("select 1"))
        storage.songs_ready()
        asks_ = []
        tells = lambda conn, cur, sql, *_: asks_.append(sql)      # noqa: E731
        sa.event.listen(db.engine, "before_cursor_execute", tells)
        twice = [storage.songs_ready(), storage.songs_ready()]
        sa.event.remove(db.engine, "before_cursor_execute", tells)
    check("that the songs' table is there is asked of the database once, and not at every play", twice == [True, True] and not asks_, json.dumps([twice, asks_]))
    check("a song put back for a play is made once, however often its drawing names it, and no more than three times its size is ever held for it", len(reads) == 1 and a == b_ and a.startswith("data:audio/mpeg;base64,") and len(a) > 5_300_000 and most < 3.3 * 4_000_000, json.dumps([len(reads), len(a), round(most / 4e6, 2)]))


@part(17)
def _():
    """WHAT IT DECIDES, a thing at a time: give_room_back, asked with a database that is none and says what it is told to. `did` is all that was done to it, in order."""
    import skribl.room as room
    from types import SimpleNamespace as NS
    M = 1_000_000
    ROOM = (200 * M, 300 * M, M)      # (a great deal to spare, what the drawings take, and the largest of them)

    class Told:
        """Drawings of these sizes, the last of them the newest, 1 to n. What each sweep leaves behind (None: kept out); how large the table is, and what there is to spare, each time
        it is asked (the last of each goes on being said); after which drawings the log has had enough (0: at once); who has one in hand, and for how many askings; and how many
        seconds a sweep takes."""
        def __init__(self, sizes, sweeps=(), whole=(100 * M,), spare=(ROOM,), full=(), held=None, slow=0):
            self.rows, self.sweeps, self.whole, self.spare, self.full, self.held, self.slow = list(enumerate(sizes, 1))[::-1], list(sweeps), list(whole), list(spare), full, dict(held or {}), slow
            self.did, self.open, self.unkept, self.its_own, self.keeps, self.last, self.clock = [], False, False, False, True, 0, 0.0

        def get_bind(self):
            return NS(dialect=NS(name="postgresql"))

        def connection(self):
            self.open = True
            return NS(detach=lambda: setattr(self, "its_own", True))

        def execute(self, what, values=None):
            self.open = True
            return NS(all=lambda: [r for r in self.rows if self.before is None or r[0] < self.before])

        def again(self, i):
            self.open = True
            self.unkept and self.did.append("NOT KEPT BEFORE THE NEXT")
            self.keeps and not self.its_own and self.did.append("ON A CONNECTION THAT STAYS OPEN")
            self.unkept = True
            busy, self.held[i] = self.held.get(i, 0) > 0, self.held.get(i, 0) - 1
            self.did.append(-i if busy else i)
            self.last = i
            return not busy

        def commit(self):
            self.open = self.unkept = self.its_own = False

        def asks(self, of):
            self.open = True
            return of.pop(0) if len(of) > 1 else of[0]

        def sweep(self):
            self.open and self.did.append("SWEPT WITH SOMETHING OF ITS OWN OPEN")
            self.did.append("sweep")
            self.clock += self.slow
            return self.sweeps.pop(0) if self.sweeps else 0

        def rest(self, most):
            self.open = True
            return self.last in self.full

        def tick(self):
            self.clock += .01
            return self.clock

        def ask(self, before=None, seconds=60.0, commit=True):
            """What it did, and what it answered: written, before, left, and which of more, waits and rests."""
            self.before = before
            was = room.session, room._sweep, room._spare, room._whole, room._again, room.wants_rest, room.time
            room.session, room._sweep, room._spare, room._whole, room._again, room.wants_rest = lambda: self, self.sweep, lambda s: self.asks(self.spare), lambda s: self.asks(self.whole), lambda s, i: self.again(i), self.rest
            room.time = NS(monotonic=self.tick, sleep=lambda s: self.did.append(f"wait {s}"))
            try:
                self.keeps = bool(commit)
                got = room.give_room_back(before=before, seconds=seconds, commit=self.commit if commit else None)
            finally:
                room.session, room._sweep, room._spare, room._whole, room._again, room.wants_rest, room.time = was
            commit and self.open and got["written"] and self.did.append("ITS OWN LOOK LEFT OPEN")
            return [self.did, got["written"], got["before"], got["left"], " ".join(k for k in ("more", "waits", "rests") if got[k])]
    TWELVE, down = [400_000] * 12, lambda a, b: list(range(a, b - 1, -1))      # noqa: E731

    def told(what, *asked):
        """Each of them (name, what it did and answered, what it should)."""
        check(what, all(got == want for _, got, want in asked), json.dumps([[n, got, want] for n, got, want in asked if got != want]))
    told("the newest first, each kept before the next; a megabyte the first time and then an eighth of the room there is, sixteen at the most and one at the least, before what was let go of is made room again; and at the end of every go",
         ("twelve of .4 MB", Told(TWELVE).ask(), [["sweep", 12, 11, "sweep", *down(10, 1), "sweep"], 12, 1, 0, ""]),
         ("24 MB to spare", Told(TWELVE, spare=[(24 * M, 100 * M, M)]).ask(), [["sweep", 12, 11, "sweep", *down(10, 4), "sweep", 3, 2, 1, "sweep"], 12, 1, 0, ""]),
         ("4 MB to spare", Told(TWELVE[:6], spare=[(4 * M, 5 * M, M)]).ask(), [["sweep", 6, 5, "sweep", 4, 3, "sweep", 2, 1, "sweep"], 6, 1, 0, ""]),
         ("larger ones", Told([3 * M] * 12, spare=[(200 * M, 300 * M, 3 * M)]).ask(), [["sweep", 12, "sweep", *down(11, 7), "sweep", *down(6, 2), "sweep", 1, "sweep"], 12, 1, 0, ""]),
         ("gone on with", Told(TWELVE).ask(before=9), [[*down(8, 1), "sweep"], 8, 1, 0, ""]),
         ("by the clock", Told(TWELVE).ask(seconds=0), [["sweep", 12, "sweep"], 1, 12, 11, "more"]),
         ("nobody's commit", Told(TWELVE).ask(commit=False), [[12], 1, 12, 11, "more"]),
         ("none there", Told([]).ask(), [["sweep", "sweep"], 0, 0, 0, ""]))
    told("IT STOPS AND SAYS SO where what it lets go of is no room: what somebody has open keeps a hundred pieces or more after three sweeps half a second apart, or something else has the table in its care, before the first, as it goes, and at the end; or the table is a megabyte larger than it was",
         ("ninety-nine left", Told(TWELVE, sweeps=[99, 99]).ask(seconds=0), [["sweep", 12, "sweep"], 1, 12, 11, "more"]),
         ("a hundred, three times", Told(TWELVE, sweeps=[100, 100, 100]).ask(), [["sweep", "wait 0.5", "sweep", "wait 0.5", "sweep"], 0, 0, 0, "waits"]),
         ("a hundred, and gone at the third", Told(TWELVE[:1], sweeps=[100, 100, 0]).ask(), [["sweep", "wait 0.5", "sweep", "wait 0.5", "sweep", 1, "sweep"], 1, 1, 0, ""]),
         ("kept out before the first", Told(TWELVE, sweeps=[None]).ask(), [["sweep"], 0, 0, 0, "waits"]),
         ("kept out as it is swept again", Told(TWELVE, sweeps=[100, None]).ask(), [["sweep", "wait 0.5", "sweep"], 0, 0, 0, "waits"]),
         ("kept out as it goes", Told(TWELVE, sweeps=[0, None]).ask(), [["sweep", 12, 11, "sweep"], 2, 11, 0, "waits"]),
         ("held as it goes", Told(TWELVE, sweeps=[0, 500, 500, 500]).ask(), [["sweep", 12, 11, "sweep", "wait 0.5", "sweep", "wait 0.5", "sweep"], 2, 11, 0, "waits"]),
         ("larger as it goes", Told(TWELVE, whole=[100 * M, 101 * M + 1]).ask(), [["sweep", 12, 11, "sweep"], 2, 11, 0, "waits"]),
         ("a megabyte larger and no more", Told(TWELVE, whole=[100 * M, 101 * M]).ask(), [["sweep", 12, 11, "sweep", *down(10, 1), "sweep"], 12, 1, 0, ""]),
         ("kept out at the end", Told(TWELVE, sweeps=[0, 0, None]).ask(), [["sweep", 12, 11, "sweep", *down(10, 1), "sweep"], 12, 1, 0, "waits"]),
         ("held at the end of a go, and there is more", Told(TWELVE, sweeps=[0, 100, 100, 100]).ask(seconds=0), [["sweep", 12, "sweep", "wait 0.5", "sweep", "wait 0.5", "sweep"], 1, 12, 0, "waits"]),
         ("larger at the end", Told(TWELVE, whole=[100 * M, 100 * M, 102 * M]).ask(), [["sweep", 12, 11, "sweep", *down(10, 1), "sweep"], 12, 1, 0, "waits"]))
    again_ = lambda n: ["wait 0.5", "sweep"] * n      # noqa: E731
    told("AT THE VERY END ONE PIECE LEFT IS AS BAD AS MANY: once all of them are written, or it is as near as it comes, it is swept until none is left, eight times and about five seconds at the most; and then it says so, unless it is as near as it comes all the same",
         ("one left, and then none", Told(TWELVE[:2], sweeps=[0, 1, 0]).ask(), [["sweep", 2, 1, "sweep", *again_(1)], 2, 1, 0, ""]),
         ("a hundred, and let go of at the fourth", Told(TWELVE[:2], sweeps=[0, 100, 100, 100, 0]).ask(), [["sweep", 2, 1, "sweep", *again_(3)], 2, 1, 0, ""]),
         ("one left, all along", Told(TWELVE[:2], sweeps=[0] + [1] * 9).ask(), [["sweep", 2, 1, "sweep", *again_(7)], 2, 1, 0, "waits"]),
         ("one left all along, and as near as it comes", Told(TWELVE[:2], sweeps=[0] + [1] * 9, spare=[ROOM, (M, 300 * M, .4 * M)]).ask(), [["sweep", 2, 1, "sweep", *again_(7)], 2, 1, 0, ""]),
         ("one left, and a sweep takes two seconds", Told(TWELVE[:2], sweeps=[0] + [1] * 9, slow=2).ask(), [["sweep", 2, 1, "sweep", *again_(2)], 2, 1, 0, "waits"]),
         ("one left, and a sweep takes six: three times all the same", Told(TWELVE[:2], sweeps=[0, 1, 1, 0], slow=6).ask(), [["sweep", 2, 1, "sweep", *again_(2)], 2, 1, 0, ""]),
         ("one left as it is as near as it comes", Told(TWELVE, sweeps=[0, 0, 1, 0], spare=[ROOM, (M, 300 * M, .4 * M)]).ask(), [["sweep", 12, 11, "sweep", "sweep", *again_(1)], 2, 11, 0, ""]),
         ("and not where there is more", Told(TWELVE, sweeps=[0, 1]).ask(seconds=0), [["sweep", 12, "sweep"], 1, 12, 11, "more"]))
    told("as near as it comes is asked at the start of a go, and again each time it is swept; and a very large one is written again like any other, where there is room for it",
         ("one of twenty-four megabytes", Told(TWELVE[:2], spare=[(200 * M, 300 * M, 24 * M)]).ask(), [["sweep", 2, 1, "sweep"], 2, 1, 0, ""]),
         ("at the start", Told(TWELVE, spare=[(M, 300 * M, .4 * M)]).ask(), [["sweep"], 0, 0, 0, ""]),
         ("gone on with", Told(TWELVE, spare=[(M, 300 * M, .4 * M)]).ask(before=9), [[], 0, 9, 0, ""]),
         ("as it goes", Told(TWELVE, spare=[ROOM, (M, 300 * M, .4 * M)]).ask(), [["sweep", 12, 11, "sweep", "sweep"], 2, 11, 0, ""]))
    told("one in somebody's hands at its turn is come back to at the end, once what was let go of is room again, eight times, a twentieth of a second apart, and not waited for; and not where nothing would be room after it",
         ("let go of at the third asking", Told(TWELVE[:4], held={3: 2}).ask(), [["sweep", 4, -3, "sweep", 2, 1, "sweep", "wait 0.05", -3, "wait 0.05", 3, "sweep"], 4, 1, 0, ""]),
         ("never", Told(TWELVE[:2], held={2: 99}).ask(), [["sweep", -2, 1, "sweep", *["wait 0.05", -2] * 8, "sweep"], 2, 1, 0, ""]),
         ("and something is open", Told(TWELVE, held={12: 99}, sweeps=[0, None]).ask(), [["sweep", -12, 11, "sweep"], 2, 11, 0, "waits"]),
         ("and that is as near as it comes", Told(TWELVE, held={12: 1}, spare=[ROOM, (M, 300 * M, .4 * M)]).ask(), [["sweep", -12, 11, "sweep", "sweep", "wait 0.05", 12, "sweep"], 2, 11, 0, ""]))
    told("IT RESTS where the log has had enough: at once, with nothing touched and the place it was at said; or after the drawing that was too much, which is kept, and swept after; and not where nothing is left to do, nor where it stops for more than that",
         ("at once", Told(TWELVE, full=(0,)).ask(), [[], 0, None, 12, "more rests"]),
         ("at once, gone on with", Told(TWELVE, full=(0,)).ask(before=5), [[], 0, 5, 4, "more rests"]),
         ("at once, with none to go", Told(TWELVE, full=(0,)).ask(before=1), [[], 0, 1, 0, ""]),
         ("after the third", Told(TWELVE, full=(10,)).ask(), [["sweep", 12, 11, "sweep", 10, "sweep"], 3, 10, 9, "more rests"]),
         ("after the last", Told(TWELVE, full=(1,)).ask(), [["sweep", 12, 11, "sweep", *down(10, 1), "sweep"], 12, 1, 0, ""]),
         ("and something is open", Told(TWELVE, full=(12,), sweeps=[0, None]).ask(), [["sweep", 12, "sweep"], 1, 12, 0, "waits"]),
         ("with nobody's commit", Told(TWELVE, full=(12,)).ask(commit=False), [[12], 1, 12, 11, "more rests"]))
    was, storage.log_standing = storage.log_standing, lambda: 5
    try:
        rest_ = [storage.wants_rest(4), storage.wants_rest(5), storage.wants_rest()]
        storage.LOG = 4
        rest_.append(storage.wants_rest())
    finally:
        storage.log_standing, storage.LOG = was, float("inf")
    check("as near as it comes is a twelfth of what the drawings take, or less than the largest of them; and the log has had enough past a hundred and sixty megabytes, or what it is told",
          [room._near(*x) for x in ((11, 132, 0), (11, 133, 0), (5, 0, 5), (6, 0, 5))] == [False, True, True, False] and rest_ == [True, False, False, True] and 100 * M <= LOG <= 200 * M, json.dumps([rest_, LOG]))


@part(17)
def _():
    """WHAT A SWEEP SAYS, as each PostgreSQL words it, and heard by each driver's own way."""
    import skribl.room as room
    from types import SimpleNamespace as NS
    new = ['vacuuming "blooby.public.skribl_posts"', 'finished vacuuming "blooby.public.skribl_posts": index scans: 1\npages: 0 removed, 31 remain, 31 scanned (100.00% of total)\ntuples: 12 removed, 305 remain, 9 are dead but not yet removable',
           'vacuuming "blooby.pg_toast.pg_toast_16443"', 'finished vacuuming "blooby.pg_toast.pg_toast_16443": index scans: 1\npages: 0 removed, 4100 remain, 4100 scanned (100.00% of total)\ntuples: 400 removed, 12300 remain, 361 are dead but not yet removable\nremovable cutoff: 901, which was 1 XIDs old when operation ended']
    old = ['vacuuming "public.skribl_posts"', '"skribl_posts": found 12 removable, 314 nonremovable row versions in 31 out of 31 pages\n9 dead row versions cannot be removed yet, oldest xmin: 901\nThere were 3 unused item identifiers.',
           'vacuuming "pg_toast.pg_toast_16443"', '"pg_toast_16443": found 400 removable, 12661 nonremovable row versions in 4100 out of 4100 pages\n361 dead row versions cannot be removed yet, oldest xmin: 901']
    check("how many dead pieces a sweep had to leave is read off what it says of the drawings' pieces, and not of their rows, in PostgreSQL's words since 15 and before; told that the table is not theirs to sweep, it was not done; and with nothing heard, or in another language, none is taken to be left",
          [room._left(x) for x in (new, old, new[:2], ['permission denied to vacuum "skribl_posts", skipping it'], [], ['Vacuum von "pg_toast.pg_toast_16443"', '"pg_toast_16443": 361 tote'])] == [361, 361, None, None, 0, 0], "")

    class Psycopg:
        def __init__(self):
            self.on = []

        def add_notice_handler(self, f):
            self.on.append(f)

        def remove_notice_handler(self, f):
            self.on.remove(f)

        def says(self, *a):
            [f(NS(message_primary=a[0], message_detail=a[1] if len(a) > 1 else None)) for f in self.on]

    class Psycopg2:
        def __init__(self):
            self.notices = ["INFO:  an old one: 500 are dead but not yet removable"]

        def says(self, *a):
            self.notices.append("INFO:  " + a[0] + ("\nDETAIL:  " + a[1] if len(a) > 1 else "") + "\n")
    heard = []
    for own in (Psycopg(), Psycopg2(), Psycopg2()):
        for _ in range(2):
            with room._hearing(own) as said:
                own.says('"pg_toast_16443": found 400 removable', "361 dead row versions cannot be removed yet")
            heard.append([len(said), room._left(said), len(getattr(own, "on", []))])
    with room._hearing(object()) as said:
        pass
    check("what it says is heard by psycopg's way and by psycopg2's, its detail too, each time anew and nothing twice, and the hearer is taken off again", heard == [[1, 361, 0]] * 6 and said == [], json.dumps(heard))


@part(18)
def _():
    """POSTGRESQL'S OWN WORD, for what part 17 was told."""
    import skribl.room as room
    from skribl import give_room_back, put_songs_away
    from sqlalchemy.orm import Session
    if not PG:
        with app.test_request_context("/", base_url=BASE):
            check("SQLite keeps no such log, and nothing rests for it", storage.log_standing() == 0 and not storage.wants_rest(0), "")
        return
    # (ONLY ITS OWN DRAWINGS: among all the other parts left, what these leave is so little that it is as near as it comes already. The last part there is: nobody wants the others any more.)
    with OWN.connect() as c:
        c.execute("truncate skribl_posts, skribl_songs cascade")
    noise = lambda n, seed: base64.b64encode(random.Random(seed).randbytes(n)).decode()      # noqa: E731
    large = lambda what, n: planted(wav(what, 2_000), lambda p: p.update(kept={"as": noise(n, what)}, music=None) or p["frames"][0].update(music=None))      # noqa: E731
    table = lambda: one("select pg_total_relation_size('skribl_posts')")[0]      # noqa: E731

    def put_by():
        """What the log holds, let go of (a checkpoint), as PostgreSQL does of itself every few minutes."""
        with OWN.connect() as c:
            c.execute("checkpoint")
    # HOW MUCH LOG STANDS: what was written since the last checkpoint, and anybody may ask (the database a host rents lets it be nobody's master).
    for _ in range(5):      # (another suite on the same server writes in it too)
        put_by()
        with app.test_request_context("/", base_url=BASE):
            low = storage.log_standing()
        large("into the log", 900_000)
        with app.test_request_context("/", base_url=BASE):
            high = storage.log_standing()
            db.session.execute(sa.text("create role songs_plain"))      # (gone again with this transaction)
            db.session.execute(sa.text("set local role songs_plain"))
            plain = storage.log_standing()
            db.session.rollback()
        if low < 400_000:
            break
    # (from where it must be kept, and not from the checkpoint's own record, written after it: the two are a hundred bytes apart at rest, and all a busy minute writes where it is not)
    put_by()
    since = lambda of: int(one(f"select pg_current_wal_lsn() - {of} from pg_control_checkpoint()")[0])      # noqa: E731
    for _ in range(40):
        was_ = since("redo_lsn")
        with app.test_request_context("/", base_url=BASE):
            said_ = storage.log_standing()
        if since("redo_lsn") == was_:      # (nobody wrote a word of it meanwhile)
            break
        time.sleep(.05)
    from_redo = said_ == was_ != since("checkpoint_lsn")
    with app.test_request_context("/", base_url=BASE):      # (and where a database has been told otherwise, nothing rests, and the request it was asked in goes on)
        for q in ("create role songs_refused", "revoke execute on function pg_control_checkpoint() from public", "set local role songs_refused"):
            db.session.execute(sa.text(q))
        refused = [storage.log_standing(), storage.wants_rest(0), db.session.execute(sa.text("select 7")).scalar()]
        db.session.rollback()
    check("how much of its log PostgreSQL has still to put away is what it wrote since it last did, and anybody it lets in may ask; where it has been told to let nobody, nothing rests for it and nothing is spoilt",
          low < 400_000 and high - low > 1_200_000 and plain >= high and from_redo and refused == [0, False, 7], json.dumps([low, high, plain, refused, from_redo, said_, was_]))

    def rested(ask, done):
        """Asked until there is no more, its log let go of wherever it rests: [how many it did each time it was asked, and what it did when asked again with nothing let go of]."""
        put_by()
        went, again_, at = [], [], None
        for _ in range(60):
            got = ask(at)
            went.append(got[done])
            at = got["before"] if "before" in got else got["after"]
            if not got["more"]:
                return went, again_, got
            if got["rests"]:
                again_.append(ask(at)[done])
                put_by()
        return went, again_, got
    for i in range(6):
        from_before(wav(f"rests {i}", 700_000), words=f"rests {i}")
        large(f"rests too {i}", 400_000)
    storage.LOG = 3_000_000
    try:
        with app.test_request_context("/", base_url=BASE):
            songs_, idle, _ = rested(lambda at: put_songs_away(after=at or 0, seconds=60, commit=db.session.commit), "moved")
        full = table()
        with app.test_request_context("/", base_url=BASE):
            room_, idle2, last = rested(lambda at: give_room_back(before=at, seconds=60, commit=db.session.commit), "written")
    finally:
        storage.LOG = float("inf")
    check("the songs are moved, and the room given back, as much at a time as the log may hold, and no more of either until the database has let go of it; and all of it is done in the end",
          sum(songs_) == 6 and len(songs_) >= 3 and max(songs_) <= 3 and len(room_) >= 2 and not any(idle + idle2) and len(idle) >= 2 and idle2 and not last["waits"] and table() < full - 3_000_000, json.dumps([songs_, idle, room_, idle2, last, full, table()]))
    # SOMEBODY CHANGES A DRAWING BETWEEN THE SWEEP AND THE QUESTION, every time: pieces the sweep has not met, and nobody has the database open. (Its statistics say they are dead, and the
    # version the fourth cold read was given asked those: it stopped, and said that the database was in use.)
    busy = one("select id from skribl_posts where public_id = ?", p=sid_of(large("changed all the time", 500_000)))[0]
    for i in range(3):
        from_before(wav(f"busy {i}", 900_000), words=f"busy {i}")
    moved_all()
    full, changed = table(), []

    def somebody(conn, cur, sql, *_):
        if sql.startswith("VACUUM"):
            c = OWN.connect()
            c.execute("update skribl_posts set payload_json = cast(cast(payload_json as text) as json) where id = ?", (busy,))
            c.close()      # (what it let go of is handed in as it goes)
            for _ in range(100):      # (it is handed in as that connection's own end of the database goes, a moment after)
                said_ = one("select pg_stat_get_dead_tuples(reltoastrelid) from pg_class where oid = 'skribl_posts'::regclass")[0]
                if said_ >= 200:
                    break
                time.sleep(.02)
            changed.append(said_)
    with app.test_request_context("/", base_url=BASE):
        sa.event.listen(db.engine, "after_cursor_execute", somebody)
        try:
            for _ in range(20):      # (held back by another suite on the same server, it says so, and is asked again)
                del changed[:]
                free = give_room_back(seconds=60, commit=db.session.commit)
                if not free["waits"]:
                    break
                time.sleep(.5)
        finally:
            sa.event.remove(db.engine, "after_cursor_execute", somebody)
    check("somebody changing a drawing between each sweep and what is asked after it is not somebody who has had the database open: it goes on, and the room is given back", not free["waits"] and len(changed) >= 3 and sum(n >= 200 for n in changed) >= 3 and table() < full - 2_000_000, json.dumps([free, changed, full, table()]))
    # A HOST WITH ONE CONNECTION, and no more to be had: what it sweeps with is that one, so nothing of the session's own is open then.
    for i in range(3):
        from_before(wav(f"one connection {i}", 900_000), words=f"one {i}")
    moved_all()
    with app.app_context():
        tiny = sa.create_engine(db.engine.url, pool_size=1, max_overflow=0, pool_timeout=2)
    full, was_ = table(), (room.session, storage._session)
    with Session(tiny) as only:
        room.session = storage._session = lambda: only
        try:
            storage.LOG = 10 ** 12      # (asked each time, as it is anywhere)
            with OWN.connect() as c:
                c.execute("begin")
                c.execute("select txid_current()").fetchone()
                with app.test_request_context("/", base_url=BASE):
                    db.session.execute(sa.text("update skribl_posts set payload_json = cast(cast(payload_json as text) as json) where id = :i"), {"i": busy})
                    db.session.commit()
                    db.session.remove()
                held = give_room_back(seconds=60, commit=only.commit)
                c.execute("rollback")
            only.commit()
            for _ in range(20):
                let = give_room_back(seconds=60, commit=only.commit)
                if not let["waits"]:
                    break
                time.sleep(.5)
        finally:
            room.session, storage._session = was_
            storage.LOG = float("inf")
    tiny.dispose()
    check("a host that has one connection and no other is told that somebody has the database open, and once they have not its room is given back", held["waits"] and held["written"] == 0 and not let["waits"] and let["written"] > 0 and table() < full - 2_000_000, json.dumps([held, let, full, table()]))
    # TINY DRAWINGS ARE IN THEIR ROWS, and a row written again stays where it is: what is empty among them is for others like them, and is not asked for.
    with app.test_request_context("/", base_url=BASE):
        give_room_back(seconds=60, commit=db.session.commit)
        db.session.execute(sa.text("""insert into skribl_posts (public_id, title, payload_json, has_audio, delete_token_hash, created_at, visibility, views_total)
            select 'tiny' || g, '', json_build_object('frames', '[]'::json, 'k', (select string_agg(md5(g::text || i::text), '') from generate_series(1, 45) i)), false, repeat('x', 64), now(), 'public', 0 from generate_series(1, 6000) g"""))
        db.session.commit()
        db.session.execute(sa.text("delete from skribl_posts where public_id like 'tiny%' and mod(id, 4) <> 0"))
        db.session.commit()
        room._sweep()
        among = next((p for p in room_taken() if p["what"] == "empty"), {})
        db.session.commit()
        none = give_room_back(seconds=60, commit=db.session.commit)
        db.session.execute(sa.text("delete from skribl_posts where public_id like 'tiny%'"))
        db.session.commit()
    check("what is empty among the rows of tiny drawings is said to be empty, as much as it is, and not that it can be given back; and none of them is written again for it", 6_300_000 < among.get("bytes", 0) < 7_600_000 and among["to_give"] == 0 and none == NOTHING, json.dumps([among, none]))
    # WHAT IS LONG OF A DRAWING'S ROW, AND IS NOT THE DRAWING: what it shows, and its words, in hundreds of Chinese letters, are kept in pieces beside it too. They are counted as drawings', and
    # not as room to give (all of it is full here: nothing is to be given, and nothing is written again for it)...
    with app.test_request_context("/", base_url=BASE):
        db.session.execute(sa.text("""insert into skribl_posts (public_id, title, payload_json, told, has_audio, delete_token_hash, created_at, visibility, views_total)
            select 'told' || g, '', json_build_object('frames', '[]'::json, 'k', (select string_agg(md5(g::text || i::text), '') from generate_series(1, 320) i)),
            (select string_agg(chr(19968 + (('x' || substr(md5(g::text || i::text || 'told'), 1, 6))::bit(24)::int % 8000)), '') from generate_series(1, 500) i), false, repeat('x', 64), now(), 'public', 0 from generate_series(1, 600) g"""))
        db.session.commit()
    with OWN.connect() as c:
        c.execute("vacuum full skribl_posts")
    with app.test_request_context("/", base_url=BASE):
        words_ = [room._spare(db.session)[0], next((p["to_give"] for p in room_taken() if p["what"] == "empty"), 0)]
        db.session.commit()
        words_.append(give_room_back(seconds=60, commit=db.session.commit)["written"])
        db.session.execute(sa.text("delete from skribl_posts where public_id like 'told%'"))
        db.session.commit()
    check("what is long of a drawing and is not the drawing is the drawing's all the same: where nothing is empty but for that, there is nothing to give, and none is written again", words_ == [0, 0, 0], json.dumps(words_))
    # ...and stood in the last page, with all that was empty under them. They are written again with it, to the letter. (With no room anywhere in the table to begin with: they stood at the front of it at first, and this row was green with none of it.)
    with OWN.connect() as c:
        c.execute("vacuum full skribl_posts")
    for i in range(4):
        from_before(wav(f"under long words {i}", 900_000), words=f"under {i}")
    long_, rnd = large("the last, and long words", 60_000), random.Random(8)
    zh = lambda n: "".join(chr(0x4E00 + rnd.randrange(8000)) for _ in range(n))      # noqa: E731
    told_, said_ = zh(500), zh(300)
    with app.test_request_context("/", base_url=BASE):
        db.session.execute(sa.text("update skribl_posts set told = :t, caption = :c where public_id = :p"), {"t": told_, "c": said_, "p": sid_of(long_)})
        db.session.commit()
    moved_all()
    full = table()
    last_ = one("select id from skribl_posts where public_id = ?", p=sid_of(long_))[0]
    # (and somebody's hold on it that is in nobody's way, as whatever names a drawing takes, is not in this one's)
    with OWN.connect() as c:
        c.execute("begin")
        c.execute("select id from skribl_posts where id = ? for key share", (last_,))
        with app.test_request_context("/", base_url=BASE):
            shared = room._again(db.session, last_)
            db.session.rollback()
        c.execute("rollback")
    with app.test_request_context("/", base_url=BASE):
        for _ in range(20):
            room_ = give_room_back(seconds=60, commit=db.session.commit)
            if not room_["waits"]:
                break
            time.sleep(.5)
    check("what is long of a drawing's row and is not the drawing, what it shows and its words in hundreds of Chinese letters, is brought along, and is the same to the letter; and a hold on it that is in nobody's way is not in this one's",
          table() < full - 3_000_000 and tuple(one("select told, caption from skribl_posts where id = ?", i=last_)) == (told_, said_) and shared is True, json.dumps([full, table(), room_, shared]))
    # CARRIED PACKED, AS IT IS KEPT, and never unpacked and packed again: a drawing of 200,000 points is three megabytes as it is kept and eighteen as it is read, and PostgreSQL had that five times
    # over as it was. What it is packed by says so: made again, it would have been by the other way there is now.
    with app.test_request_context("/", base_url=BASE):
        by = lambda: db.session.execute(sa.text("select pg_column_compression(payload_json), pg_column_size(payload_json), md5(payload_json::text) from skribl_posts where id = :i"), {"i": last_}).one()      # noqa: E731
        db.session.execute(sa.text("set local default_toast_compression = 'pglz'"))
        db.session.execute(sa.text("update skribl_posts set payload_json = json_build_object('frames', '[]'::json, 'k', repeat('a line of it, ', 400000)) where id = :i"), {"i": last_})
        db.session.commit()
        was_, other = by(), "lz4"
        try:
            db.session.execute(sa.text(f"set local default_toast_compression = '{other}'"))
        except sa.exc.DBAPIError:      # (a PostgreSQL made without it has only the one way, and cannot say)
            db.session.rollback()
            other = None
        went, now_ = room._again(db.session, last_), by()
        # (...and once more before anything is kept, as a host that keeps its own transaction may ask; and nothing of it is left behind: it was a copy of a whole drawing)
        twice_ = room._again(db.session, last_)
        db.session.commit()
        twice_ = [twice_, db.session.execute(sa.text("select count(*) from pg_class where relname = 'skribl_again'")).scalar(), by() == was_]
        db.session.rollback()
    check("a drawing is written again packed, as it is kept: nothing of it is unpacked for it, and the table it was carried in is gone with it", went is True and was_ == now_ and was_[0] == "pglz" and other == "lz4" and was_[1] < 200_000 and twice_ == [True, 0, True], json.dumps([list(was_), list(now_), other, twice_]))
    # THE CONNECTION EACH IS MOVED ON IS CLOSED WITH IT, and the next has one of its own: what PostgreSQL took for a drawing it keeps for as long as that is open, and those a site leaves open went from
    # 22 MB to 119 over a press. A small server was stopped by it, twelve times in twelve, with people on the site (the seventh cold read).
    for i in range(3):
        from_before(wav(f"closed after {i}", 900_000), words=f"closed {i}")
    on_, moved_on = [], []

    def notes(conn, cur, sql, *_):
        if "CREATE TEMPORARY TABLE skribl_again" in sql or "FOR NO KEY UPDATE" in sql and "payload_json" in sql.split(" FROM ")[0]:
            on_.append(conn.connection.dbapi_connection.info.backend_pid)
    with app.test_request_context("/", base_url=BASE):
        sa.event.listen(db.engine, "before_cursor_execute", notes)
        try:
            for ask in (put_songs_away, give_room_back):
                del on_[:]
                got = ask(seconds=60, commit=db.session.commit)
                moved_on.append([got.get("moved", got.get("written")), len(on_), sorted(set(on_))])
        finally:
            sa.event.remove(db.engine, "before_cursor_execute", notes)
            db.session.remove()
    for _ in range(60):      # (one that is closed is gone a moment after)
        left_ = one("select count(*) from pg_stat_activity where pid in (%s)" % ",".join(str(p) for m in moved_on for p in m[2]))[0]
        if not left_:
            break
        time.sleep(.05)
    check("each drawing is moved, and written again, on a connection of its own, which is closed with it: what the database took for it is given back", moved_on[0][0] == 3 and moved_on[1][0] >= 3 and all(len(m[2]) == m[1] >= m[0] for m in moved_on) and left_ == 0, json.dumps([moved_on, left_]))
    # A TABLE THAT IS NOT THEIRS TO SWEEP: the database says so and passes it by, and nothing let go of would be room again; so nothing is written, and it is said.
    role = f"songs_guest_{random.randrange(10 ** 9)}"
    with OWN.connect() as c:
        for q in (f"create role {role}", f"grant usage on schema public to {role}", f"grant select, insert, update, delete on all tables in schema public to {role}"):
            c.execute(q)
    for i in range(3):
        from_before(wav(f"a guest's {i}", 900_000), words=f"guest {i}")
    moved_all()
    with app.app_context():
        guest = sa.create_engine(db.engine.url, connect_args={"options": f"-c role={role}"})
    full, was_ = table(), (room.session, storage._session)
    try:
        with Session(guest) as s_:
            room.session = storage._session = lambda: s_
            who = s_.execute(sa.text("select current_user")).scalar()
            not_theirs = [give_room_back(seconds=60, commit=s_.commit) for _ in range(2)]
    finally:
        room.session, storage._session = was_
        guest.dispose()
        with OWN.connect() as c:
            c.execute(f"drop owned by {role}")
            c.execute(f"drop role {role}")
    check("where the table is not theirs to sweep, and nothing let go of would be room again, nothing is written, at any press, and it is said", who == role and not_theirs == [dict(NOTHING, waits=True)] * 2 and table() <= full, json.dumps([who, not_theirs, full, table()]))


R.end(19)
