"""EACH SONG KEPT ONCE (FUTURE.md 6bq; the owner, Jan 1: "Yes", to "Shall I make Blooby keep each song once...?").

   1. ONCE: three drawings with one song, a draw-back on one and a change to another hold one song between them, byte for byte what was sent, and weigh what a drawing weighs; a photo stays in its drawing;
      and whoever is handed one is handed it as ever, with its song in it.
   2. TOGETHER OR NOT AT ALL: a post that is not made leaves no song, and a song is there as soon as its post is.
   3. GONE WITH THE LAST: taken back from one it stays for the others, and from the last it goes in the same moment: a post deleted, a song taken out of one, a person gone.
   4. TWO AT ONCE, on a database that can have two: somebody takes back the last drawing with a song as somebody else posts it, and it is there for them.
   5. WHO MAY HEAR IT: whoever may see one of the drawings it is in, and nobody else, by the drawing's own rule: a block, one taken down, one only its maker has.
   6. HOW IT IS HANDED OUT: asked about every time and sent once; a piece of it where a piece is asked for.
   7. THE VERSION TO GO BACK TO puts nothing in: a new song stays in its drawing; one that is there is played, carried along by a change, drawn back on and let go.
   8. A SITE WHOSE TABLE IS NOT THERE YET is as it was.
   9. THE ROOM CARD counts songs where they are, and a drawing as a drawing.
  10. NOBODY IS EVER IN SOMEBODY ELSE'S WAY, AND NO SONG IS LEFT THAT NOBODY HOLDS (the two cold reads, Jan 1): the drawing's row first and then its songs, by their names, everywhere; a song let go
      once the deletion is in, with nobody waited for; a host that goes back on it, or says it a piece at a time; a post that comes to nothing, a drawing taken back as its song is moved, a person
      leaving, two changes at once, two songs changed for each other, the last two drawings that have one, a sweep; and a change that names its song on a hundred pages.

A site of its own (harness/namesite.py). SONGSONCE_ONLY=<n>[,<m>] runs those parts.
"""
import base64
from datetime import datetime, timedelta, timezone
import json
import os
import random
import struct
import threading
import time

os.environ["SKRIBL_SONGS_ONCE"] = "1"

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
    finally:
        STORE._kinds = kinds
    now, was = [handed(pids[0], m) for m in ("", "?for=edit", "?for=wrap")], [handed(as_ever, m) for m in ("", "?for=edit", "?for=wrap")]
    check("WHOEVER IS HANDED A DRAWING IS HANDED IT AS EVER, its song in it, to play, to change or to wrap: the same answer as where a song is in its drawing", url(a) in kept(as_ever)[0] and now == was and all(p["frames"][0]["music"]["data"] == url(a) for p in now), json.dumps([[len(json.dumps(p)) for p in x] for x in (now, was)]))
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


R.end(11)
