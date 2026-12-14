"""A DRAWING'S PREVIEW: THE PICTURE ALONE, AND KEPT WHERE ANYBODY MAY SEE IT
(the speed check, Nov 29; the owner's yes to its 3 and its 1).

/s/<id>/poster is every tile's picture and every player's at rest, and
/s/<id>/card.png a link's unfurl. Both read the drawing's whole payload,
routinely megabytes, for its one key, and both went out `private, no-store`,
so every visit downloaded every tile's picture again.

1. THE PICTURE ALONE, KEPT BESIDE THE DRAWING (the owner, Dec 1: "all the
   drawings take forever to load"; skribl/pictures.py): a drawing posted now
   keeps its two pictures in a row of their own as it is posted, and asked
   for each route, it is read with that row in one statement, and no
   statement reads its payload, whole or by a JSON path (read off the engine
   as sent); what is served is the drawing's own picture.
2. KEPT, SHOWN AT ONCE AND ASKED AGAIN QUIETLY: a picture anybody signed out
   could see (a public drawing, a link-only one) is `private, max-age=60,
   stale-while-revalidate=604800` with an ETag, signed out and signed in
   (skribl/routes.py, PICTURE_KEPT, which says why; it was `private,
   no-cache` from Nov 29 to Dec 1); asked again with that ETag, a 304 with
   no body.
3. NEVER A 304 FOR WHAT IT WOULD NOT SHOW: the same ETag after the author
   blocks the viewer, after the drawing goes private, after it is taken
   down, after it is deleted: the fallback, never a 304.
4. ONLY SOME: a picture only some may see (the author's own private or
   taken-down drawing, a drawn letter's) is `private, no-store` with no ETag,
   and no If-None-Match gets a 304.
5. THE DEPLOYMENT'S OPT-IN: `public, max-age=300`, with an ETag now, and a
   304 on asking again.
6. BOTH HANDS (/social/hands/picture, the site's): the same rule. Both
   hands as anybody is shown them are kept and asked again; as only their
   author still sees them (taken down), kept by nobody; refused across a
   block, never a 304.
7. THE SMALL ONE (the speed check's 2): /s/<id>/poster?w=s is the card at
   half its size where the editor made one (`thumbnailSmall`), the card
   where a drawing has none; one row read, by the same rules. The small
   one is an image capped as the card is, walked as the card is (so not
   counted in the payload's remainder), and in no envelope. The site's faces
   at 48px or less ask for it, the profile's big face for the card; a drawn
   comment's still and an Activity row's picture ask for it where the
   drawing has the pixels for a phone drawn at three.
8. THE ANSWERS LINE'S TILE (the site's): by the same rule.
9. A DRAWING FROM BEFORE (one posted before its pictures were kept): the
   first ask by somebody who may see it reads its two pictures by their
   JSON paths in one statement and keeps them, with the ETag it always had;
   a refused ask reads nothing and keeps nothing; its next ask is a row like
   any other; one with no picture at all is kept as copied, holding none; a
   database that will not take the copy serves the picture all the same and
   says so once; where the table is not there at all, a drawing posts and
   its picture is read by its JSON path as before; and deleted through
   Skribl's one door, its row goes in a statement of its own. And one rule
   in words: Skribl's PICTURE_KEPT and the site's are the same.

In process with Flask's test client, on the real app with the site: people
signed in with the site's own cookie and token, its hourly limits lifted for
this process alone. On PostgreSQL where SKRIBL_PG_DSN or DATABASE_URL names
one (CI's postgres jobs), on a database of its own made and dropped here, so
the JSON path is read on both engines; on a temp SQLite file otherwise. No
browser and no server: it rides the pull-request smoke job.
"""
import atexit
import base64
import hashlib
import hmac
import json
import os
import pathlib
import re
import struct
import sys
import tempfile
import uuid
import zlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from assertions import make_check  # noqa: E402

results = []
check = make_check(results)


def _pg_server():
    for name in ("SKRIBL_PG_DSN", "DATABASE_URL"):
        v = os.environ.get(name) or ""
        if v.startswith(("postgresql://", "postgresql+psycopg://", "postgres://")):
            return v
    return None


ENGINE = "sqlite"
_ADMIN = None
_NAME = "skribl_preview_" + uuid.uuid4().hex[:10]
DB_URL = f"sqlite:///{tempfile.mkdtemp(prefix='skribl-preview-')}/preview.db"
if _pg_server():
    try:
        import psycopg
        _plain = (_pg_server().replace("postgresql+psycopg://", "postgresql://", 1)
                  .replace("postgres://", "postgresql://", 1))
        _base = _plain.split("?", 1)[0].rpartition("/")[0]
        with psycopg.connect(_base + "/postgres", autocommit=True, connect_timeout=5) as _c:
            _c.execute(f'create database "{_NAME}"')
        _ADMIN = _base + "/postgres"
        DB_URL = _base.replace("postgresql://", "postgresql+psycopg://", 1) + "/" + _NAME
        ENGINE = "postgresql"
    except Exception as exc:  # noqa: BLE001 -- named but not answering: said, and read on SQLite
        print(f"  (PostgreSQL was named but would not make a database: {str(exc).splitlines()[0][:100]};"
              " read on SQLite)")


def _drop_database():
    if _ADMIN is None:
        return
    try:
        with psycopg.connect(_ADMIN, autocommit=True, connect_timeout=5) as c:
            c.execute(f'drop database if exists "{_NAME}" with (force)')
    except Exception:  # noqa: BLE001 -- a database left behind is named for this run, and harmless
        pass


atexit.register(_drop_database)
os.environ.update({"DATABASE_URL": DB_URL, "SECRET_KEY": "harness-preview-suite", "SKRIBL_SOCIAL": "1",
                   "SKRIBL_CSRF_PROTECT": "1", "SKRIBL_SOCIAL_TWO_HANDS": "1", "SKRIBL_RATE_MAX_POSTS": "1000000",
                   "SKRIBL_RATE_MAX_ATTEMPTS": "1000000"})
os.environ.pop("SKRIBL_PUBLIC_MEDIA_CACHE", None)

from app import app, db  # noqa: E402
import sqlalchemy as sa  # noqa: E402
import social.security as security  # noqa: E402
from social.models import Follow, Letter, Person, Post, new_person_id, utcnow  # noqa: E402
from skribl.models import SkriblPost, SkriblPostPicture  # noqa: E402

for _bucket in list(security.LIMITS):
    security.LIMITS[_bucket] = (10 ** 9, security.LIMITS[_bucket][1])

with app.app_context():
    db.create_all()
print(f"  (read on {ENGINE})")


def png(rgb, w=60, h=32):
    """A small PNG of one colour, made here: each drawing's own picture. With
    no colour, noise, which nothing compresses: a picture of real weight."""
    raw = b"".join(b"\x00" + (bytes(rgb) * w if rgb else os.urandom(3 * w)) for _ in range(h))

    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))


def data_url(b):
    return "data:image/png;base64," + base64.b64encode(b).decode()


def drawing(picture, n=400, small=None):
    """A Pad drawing of `n` points (a payload of some size, as a real one is),
    carrying `picture` as its thumbnail (and `small` as its small one)."""
    pts = [{"x": 20 + (i * 7) % 260, "y": 20 + (i * 13) % 160, "t": i * 16, "p": 0.5, "color": "#7c5cff", "size": 4}
           for i in range(n)]
    out = {"frames": [{"strokes": pts, "strokeGroups": [n], "background": {"color": "#101418"}}],
           "canvasSize": {"cssWidth": 300, "cssHeight": 200}, "pauseMode": "tight", "playbackMode": "replay",
           "thumbnail": data_url(picture)}
    if small is not None:
        out["thumbnailSmall"] = small if isinstance(small, str) else data_url(small)
    return out


def person(handle, name):
    with app.app_context():
        p = Person(public_id=new_person_id(), handle=handle, handle_key=handle.lower(), display_name=name,
                   user_handle=os.urandom(32), session_gen=1, age_confirmed_at=utcnow())
        db.session.add(p)
        db.session.commit()
        return p.id, p.public_id


def signed_in(public_id):
    """A test client signed in as `public_id`, as the site's own sign-in
    leaves a browser: its cookie, and the token its pages carry."""
    sid = "harness-" + public_id[-12:]
    with app.test_request_context("/"):
        site = security.site()
        cookie = site.serializer.dumps({"s": sid, "p": public_id, "g": 1})
        token = security._b64(hmac.new(site.key, ("csrf|" + sid).encode(), hashlib.sha256).digest())
    c = app.test_client()
    c.set_cookie(security.COOKIE, cookie)
    return c, {security.CSRF_HEADER: token}


def send(who, url, body):
    c, h = who
    r = c.post(url, data=json.dumps(body), content_type="application/json", headers=h)
    return r.status_code, (r.get_json(silent=True) or {})


def skribl_of(post):
    with app.app_context():
        return db.session.execute(sa.select(Post.skribl_id).where(Post.public_id == str(post or ""))).scalar()


def set_visibility(sk, value):
    with app.app_context():
        db.session.execute(sa.update(SkriblPost).where(SkriblPost.public_id == sk).values(visibility=value))
        db.session.commit()


def ask(client, url, etag=None):
    """(status, Cache-Control, ETag, body, Location) of one GET."""
    r = client.get(url, headers={"If-None-Match": etag} if etag else {})
    return (r.status_code, r.headers.get("Cache-Control"), r.headers.get("ETag"), r.get_data(),
            r.headers.get("Location"))


#: How a picture anybody may see is kept (skribl/routes.py PICTURE_KEPT, the
#: site's the same): shown from what the browser kept for a minute without
#: asking, then shown at once while it asks again quietly, for a week. The
#: words themselves are the specification here, so they are typed, not read.
KEPT = "private, max-age=60, stale-while-revalidate=604800"


def kept(got, picture):
    """A picture anybody may see, as it should leave: the picture, kept, shown at once and asked again."""
    st, cc, tag, body, _ = got
    return st == 200 and cc == KEPT and bool(tag) and tag.startswith('"') and body == picture


def again(got, tag):
    """Asked again with its ETag: a 304, no body, the same ETag and rule."""
    st, cc, tag2, body, _ = got
    return st == 304 and body == b"" and tag2 == tag and cc == KEPT


def fallback(got):
    """Refused: the poster's blank, never a 304 and never the picture."""
    st, _cc, _tag, _body, where = got
    return st == 302 and "poster-blank" in (where or "")


def nobody(got, picture):
    """A picture only some may see: shown, kept by nobody, with no ETag."""
    st, cc, tag, body, _ = got
    return st == 200 and cc == "private, no-store" and tag is None and body == picture


def show(got):
    st, cc, tag, body, where = got
    return {"status": st, "cache": cc, "etag": tag, "bytes": len(body), "to": where}


ana_id, ana_pid = person("ana", "Ana Ruiz")
bo_id, bo_pid = person("bob", "Bo Lind")
cy_id, cy_pid = person("cyd", "Cy Moss")
dee_id, dee_pid = person("dee", "Dee Hart")
with app.app_context():
    db.session.add_all([Follow(follower_id=bo_id, followed_id=ana_id), Follow(follower_id=ana_id, followed_id=dee_id),
                        Follow(follower_id=dee_id, followed_id=ana_id)])
    db.session.commit()
ANA, BO, CY, DEE = signed_in(ana_pid), signed_in(bo_pid), signed_in(cy_pid), signed_in(dee_pid)
ANON = app.test_client()

PICS = {k: png(rgb) for k, rgb in {"one": (124, 92, 255), "two": (40, 160, 90), "three": (200, 60, 120),
                                    "four": (250, 190, 40), "five": (20, 120, 220), "six": (90, 30, 60),
                                    "letter": (230, 110, 70), "hers": (120, 200, 230), "both": (60, 60, 60),
                                    "his": (210, 210, 90)}.items()}
SK = {}
for _k in ("one", "two", "three", "four", "five", "six", "hers"):
    _st, _j = send(ANA, "/social/posts", {"words": f"Drawing {_k}", "payload": drawing(PICS[_k])})
    SK[_k] = skribl_of(_j.get("post"))
    SK[_k + ":post"] = _j.get("post")
check("the instrument: seven of Ana's drawings posted, each with its own picture",
      all(SK.get(k) for k in ("one", "two", "three", "four", "five", "six", "hers")),
      json.dumps({k: v for k, v in SK.items() if ":" not in k}))

# ---------------------------------------------------------------------- 1
print("\n1 — THE PICTURE ALONE, KEPT BESIDE THE DRAWING")
_sent = []


def _listen(conn, cursor, statement, parameters, context, executemany):
    _sent.append(statement)


_PATH = re.compile(r"JSON_EXTRACT\(\s*skribl_posts\.payload_json|skribl_posts\.payload_json\s*->>", re.I)


def read_whole(statements):
    """The statements that select the payload column itself: what is left of
    each once its JSON path reads are taken out still names the column."""
    return [s for s in statements
            if s.lstrip().upper().startswith("SELECT") and "skribl_posts.payload_json" in _PATH.sub("", s)]


def read_by_path(statements):
    """The statements that read the payload by a JSON path."""
    return [s for s in statements if _PATH.search(s)]


def read_kept(statements):
    """The statements that read a drawing's kept pictures."""
    return [s for s in statements if s.lstrip().upper().startswith("SELECT") and "skribl_post_pictures" in s]


def heard(client, url, etag=None):
    """ask(), and the statements it sent, read off the engine."""
    _sent.clear()
    sa.event.listen(sa.engine.Engine, "before_cursor_execute", _listen)
    try:
        got = ask(client, url, etag)
    finally:
        sa.event.remove(sa.engine.Engine, "before_cursor_execute", _listen)
    return got, list(_sent)


def row_of(sk):
    """(card, small) of a drawing's kept row, or None where it has none."""
    with app.app_context():
        return db.session.execute(sa.select(SkriblPostPicture.card, SkriblPostPicture.small)
                                  .join(SkriblPost, SkriblPost.id == SkriblPostPicture.post_id)
                                  .where(SkriblPost.public_id == sk)).first()


for _route in ("poster", "card.png"):
    _got, _st1 = heard(ANON, f"/s/{SK['one']}/{_route}")
    _whole, _by_path, _kept1 = read_whole(_st1), read_by_path(_st1), read_kept(_st1)
    check(f"/s/<id>/{_route}: a drawing posted now is read with its kept pictures in one statement; none reads its"
          " payload, whole or by a JSON path; what is served is the drawing's own picture",
          not _whole and not _by_path and len(_kept1) == 1 and _got[0] == 200 and _got[3] == PICS["one"],
          json.dumps({"whole": [s[:160] for s in _whole], "by path": [s[:160] for s in _by_path],
                      "kept": [s[:160] for s in _kept1], "answer": show(_got), "statements": len(_st1)}))
with app.app_context():
    _stored1 = db.session.execute(sa.select(SkriblPost.payload_json).where(SkriblPost.public_id == SK["one"])).scalar() or {}
_row1 = row_of(SK["one"])
check("kept as it is posted: its row holds the card as its payload stores it, and no small one where it sent"
      " none; the payload keeps its own",
      _row1 is not None and _row1[0] == data_url(PICS["one"]) and _stored1.get("thumbnail") == _row1[0]
      and _row1[1] is None,
      json.dumps({"row": None if _row1 is None else [(_row1[0] or "")[:40], _row1[1]],
                  "payload keeps it": _stored1.get("thumbnail") == data_url(PICS["one"])}))

# ---------------------------------------------------------------------- 2
print("\n2 — KEPT AND ASKED AGAIN, WHERE ANYBODY MAY SEE IT")
P1 = f"/s/{SK['one']}/poster"
first = ask(ANON, P1)
TAG = first[2]
check("signed out, a public drawing's picture: kept, shown at once and asked again quietly (KEPT), with an ETag",
      kept(first, PICS["one"]),
      json.dumps(show(first)))
_again = ask(ANON, P1, TAG)
check("asked again with its ETag: a 304 with no body, the same ETag and the same rule", again(_again, TAG),
      json.dumps(show(_again)))
_bo, _bo2 = ask(BO[0], P1), ask(BO[0], P1, TAG)
check("signed in (a follower): the same picture, the same ETag, kept and asked again; a 304 on asking again",
      kept(_bo, PICS["one"]) and _bo[2] == TAG and again(_bo2, TAG), json.dumps([show(_bo), show(_bo2)]))
_card = ask(ANON, f"/s/{SK['one']}/card.png")
_card2 = ask(ANON, f"/s/{SK['one']}/card.png", _card[2])
check("the card (a link's unfurl) by the same rule: kept, asked again, a 304",
      kept(_card, PICS["one"]) and again(_card2, _card[2]), json.dumps([show(_card), show(_card2)]))
set_visibility(SK["five"], "unlisted")
_five = ask(ANON, f"/s/{SK['five']}/poster")
_five2 = ask(ANON, f"/s/{SK['five']}/poster", _five[2])
check("a link-only drawing (anybody with its link): kept, asked again, a 304",
      kept(_five, PICS["five"]) and again(_five2, _five[2]), json.dumps([show(_five), show(_five2)]))
_other = ask(ANON, f"/s/{SK['two']}/poster")
check("each picture its own ETag: another drawing's differs", _other[2] and _other[2] != TAG,
      json.dumps([TAG, _other[2]]))

# ---------------------------------------------------------------------- 3
print("\n3 — NEVER A 304 FOR WHAT IT WOULD NOT SHOW")
_st_block, _ = send(ANA, "/social/@cyd/block", {})
_cy = ask(CY[0], P1, TAG)
_anon_still = ask(ANON, P1, TAG)
check("Ana blocks Cy: Cy's ask with the ETag gets the blank, never a 304; signed out it is still a 304",
      _st_block == 200 and fallback(_cy) and again(_anon_still, TAG),
      json.dumps({"block": _st_block, "cy": show(_cy), "signed out": show(_anon_still)}))
TWO = f"/s/{SK['two']}/poster"
_tag_two = ask(ANON, TWO)[2]
set_visibility(SK["two"], "private")
_a, _b = ask(ANON, TWO, _tag_two), ask(BO[0], TWO, _tag_two)
check("the drawing goes private: signed out and a follower, each with the ETag, get the blank, never a 304",
      bool(_tag_two) and fallback(_a) and fallback(_b), json.dumps([show(_a), show(_b)]))
THREE = f"/s/{SK['three']}/poster"
_tag_three = ask(ANON, THREE)[2]
set_visibility(SK["three"], SkriblPost.WITHHELD)
_a, _b = ask(ANON, THREE, _tag_three), ask(BO[0], THREE, _tag_three)
check("it is taken down (withheld): signed out and a follower, with the ETag, get the blank, never a 304",
      bool(_tag_three) and fallback(_a) and fallback(_b), json.dumps([show(_a), show(_b)]))
FOUR = f"/s/{SK['four']}/poster"
_tag_four = ask(ANON, FOUR)[2]
with app.app_context():
    db.session.execute(sa.delete(SkriblPost).where(SkriblPost.public_id == SK["four"]))
    db.session.commit()
_a = ask(ANON, FOUR, _tag_four)
check("it is deleted: with the ETag, the blank, never a 304", bool(_tag_four) and fallback(_a), json.dumps(show(_a)))

# ---------------------------------------------------------------------- 4
print("\n4 — ONLY SOME: KEPT BY NOBODY")
_own, _own2 = ask(ANA[0], TWO), ask(ANA[0], TWO, _tag_two)
check("Ana's own private drawing, to Ana: `private, no-store` with no ETag; with the ETag it had, the picture"
      " again, never a 304", nobody(_own, PICS["two"]) and nobody(_own2, PICS["two"]),
      json.dumps([show(_own), show(_own2)]))
_own, _own2 = ask(ANA[0], THREE), ask(ANA[0], THREE, _tag_three)
check("her own taken-down drawing, to her: kept by nobody, never a 304",
      nobody(_own, PICS["three"]) and nobody(_own2, PICS["three"]), json.dumps([show(_own), show(_own2)]))
_st_l, _j_l = send(ANA, "/social/letters", {"to": "dee", "payload": drawing(PICS["letter"])})
with app.app_context():
    _letter_sk = db.session.execute(sa.select(Letter.skribl_id).where(Letter.public_id == str(_j_l.get("letter")))).scalar()
_L = f"/s/{_letter_sk}/poster"
_dee = ask(DEE[0], _L)
_etag_of_it = '"' + hashlib.sha1(PICS["letter"]).hexdigest() + '"'
_dee2 = ask(DEE[0], _L, _etag_of_it)
_bo_l = ask(BO[0], _L, _etag_of_it)
check("a drawn letter's picture: to its reader kept by nobody, no 304 for an ETag of its own bytes; to anybody"
      " else the blank", _st_l == 200 and nobody(_dee, PICS["letter"]) and nobody(_dee2, PICS["letter"])
      and fallback(_bo_l), json.dumps({"letter": _st_l, "dee": show(_dee), "dee again": show(_dee2),
                                        "bo": show(_bo_l)}))

# ---------------------------------------------------------------------- 5
print("\n5 — THE DEPLOYMENT'S OPT-IN")
with app.app_context():
    _vis_six = db.session.execute(sa.select(SkriblPost.visibility).where(SkriblPost.public_id == SK["six"])).scalar()
if _vis_six != "public":
    set_visibility(SK["six"], "public")
_bp = app.blueprints["skribl"]
_was = _bp.skribl_public_media_cache
_bp.skribl_public_media_cache = True
try:
    _six = ask(ANON, f"/s/{SK['six']}/poster")
    _six2 = ask(ANON, f"/s/{SK['six']}/poster", _six[2])
    _own_opt = ask(ANA[0], TWO)
finally:
    _bp.skribl_public_media_cache = _was
check("opted in: a public drawing's picture `public, max-age=300` with an ETag, and a 304 on asking again",
      _six[0] == 200 and _six[1] == "public, max-age=300" and bool(_six[2]) and _six[3] == PICS["six"]
      and _six2[0] == 304 and _six2[3] == b"" and _six2[2] == _six[2], json.dumps([show(_six), show(_six2)]))
check("...while a picture only some may see is kept by nobody even opted in", nobody(_own_opt, PICS["two"]),
      json.dumps(show(_own_opt)))

# ---------------------------------------------------------------------- 6
print("\n6 — BOTH HANDS, BY THE SAME RULE")
_ans = drawing(PICS["his"], n=60)
_ans["thumbnail"], _ans["thumbnailOwn"] = data_url(PICS["both"]), data_url(PICS["his"])
_ans["frames"][0]["strokes"] = [dict(p, color="#ff5c8a") for p in _ans["frames"][0]["strokes"]]
_st_h, _j_h = send(BO, "/social/posts", {"words": "", "draw_back": SK["hers:post"], "payload": _ans})
with app.app_context():
    _row = db.session.execute(sa.select(Post.skribl_id, Post.two_hands, Post.id)
                              .where(Post.public_id == str(_j_h.get("post")))).first()
H = f"/social/hands/picture/{_row[0] if _row else '_'}"
_h1 = ask(ANON, H)
_h2 = ask(ANON, H, _h1[2])
_hb = ask(BO[0], H)
check("both hands, as anybody signed out is shown them: kept and asked again, a 304; signed in, the same",
      _st_h == 200 and _row is not None and _row[1] and kept(_h1, PICS["both"]) and again(_h2, _h1[2])
      and kept(_hb, PICS["both"]), json.dumps({"answer": _st_h, "two hands": bool(_row and _row[1]),
                                               "signed out": show(_h1), "again": show(_h2), "bo": show(_hb)}))
_hc = ask(CY[0], H, _h1[2])
check("to Cy, across Ana's block (her drawing not shown to him): with the ETag, his own drawing's poster,"
      " never a 304", _hc[0] == 302 and "/poster" in (_hc[4] or "") and "hands" not in (_hc[4] or ""),
      json.dumps(show(_hc)))
with app.app_context():
    db.session.execute(sa.update(Post).where(Post.id == _row[2]).values(taken_down_at=utcnow()))
    db.session.commit()
_hown, _hown2, _hanon = ask(BO[0], H), ask(BO[0], H, _h1[2]), ask(ANON, H, _h1[2])
check("his answer taken down: to Bo, its author, both hands kept by nobody, never a 304; signed out, with the"
      " ETag, not them", nobody(_hown, PICS["both"]) and nobody(_hown2, PICS["both"]) and _hanon[0] == 302,
      json.dumps({"bo": show(_hown), "bo again": show(_hown2), "signed out": show(_hanon)}))

# ---------------------------------------------------------------------- 7
print("\n7 — THE SMALL ONE")
SMALL = {"card": png((124, 92, 255), w=120, h=64), "small": png((124, 92, 255), w=60, h=32)}
_st7, _j7 = send(ANA, "/social/posts", {"words": "With its small one", "payload": drawing(SMALL["card"], small=SMALL["small"])})
S7 = skribl_of(_j7.get("post"))
_s1, _st7s = heard(ANON, f"/s/{S7}/poster?w=s")
_whole7, _path7, _kept7 = read_whole(_st7s), read_by_path(_st7s), read_kept(_st7s)
_s2 = ask(ANON, f"/s/{S7}/poster?w=s", _s1[2])
_full7 = ask(ANON, f"/s/{S7}/poster")
check("?w=s: the small one, kept and asked again with its own ETag (not the card's), a 304 on asking again;"
      " the poster itself is still the card",
      _st7 == 200 and kept(_s1, SMALL["small"]) and again(_s2, _s1[2]) and kept(_full7, SMALL["card"])
      and _s1[2] != _full7[2], json.dumps({"post": _st7, "small": show(_s1), "again": show(_s2), "card": show(_full7)}))
_row7k = row_of(S7)
check("?w=s reads one row: no statement reads the payload, whole or by a JSON path; the small one is its kept"
      " row's, kept as it was posted, beside its card",
      not _whole7 and not _path7 and len(_kept7) == 1 and _row7k is not None
      and _row7k[0] == data_url(SMALL["card"]) and _row7k[1] == data_url(SMALL["small"]),
      json.dumps({"whole": [x[:160] for x in _whole7], "by path": len(_path7), "kept": len(_kept7),
                  "row": None if _row7k is None else [bool(_row7k[0]), bool(_row7k[1])]}))
_old = ask(ANON, f"/s/{SK['one']}/poster?w=s")
check("a drawing posted before there was a small one: ?w=s is its card", kept(_old, PICS["one"]), json.dumps(show(_old)))
with app.app_context():
    # A ROW FROM BEFORE: the API kept any key, so a small one nothing can show
    # may be in one (no editor sent one; anybody's own client could have).
    _row7 = db.session.execute(sa.select(SkriblPost).where(SkriblPost.public_id == SK["six"])).scalar_one()
    _row7.payload_json = dict(_row7.payload_json, thumbnailSmall="not a picture")
    # ...and from before its pictures were kept, so they are copied from it,
    # unshowable small one and all, on the ask below (section 9's way).
    db.session.execute(sa.delete(SkriblPostPicture).where(SkriblPostPicture.post_id == _row7.id))
    db.session.commit()
_junk = ask(ANON, f"/s/{SK['six']}/poster?w=s")
check("a small one that is there and cannot be shown (a row from before) gets the card, never the blank",
      kept(_junk, PICS["six"]), json.dumps(show(_junk)))
set_visibility(S7, "private")
_priv7 = ask(ANON, f"/s/{S7}/poster?w=s", _s1[2])
set_visibility(S7, "public")
check("?w=s by the same rule: a private drawing's small one to a stranger, with its ETag, is the blank, never a 304",
      fallback(_priv7), json.dumps(show(_priv7)))
_bad, _big = drawing(SMALL["card"], small="data:text/plain;base64,aGVsbG8="), drawing(SMALL["card"])
_big["thumbnailSmall"] = "data:image/png;base64," + "A" * 2_800_000
_stb, _jb = send(ANA, "/social/posts", {"words": "", "payload": _bad})
_stg, _jg = send(ANA, "/social/posts", {"words": "", "payload": _big})
check("the small one is an image, capped as the card is: one that is not an image, and one past the card's cap,"
      " are refused (a no, never a 500)", 400 <= _stb < 500 and 400 <= _stg < 500,
      json.dumps({"not an image": [_stb, str(_jb)[:120]], "past the cap": [_stg, str(_jg)[:120]]}))
_noise = png(None, w=400, h=250)
_heavy = drawing(SMALL["card"], small=_noise)
_sth, _jh = send(ANA, "/social/posts", {"words": "", "payload": _heavy})
check("a small one of 300 KB posts: walked as an image, as the card is, never counted in the payload's remainder"
      " (256 KB) as a key the schema does not know", len(_noise) > 256_000 and _sth == 200,
      json.dumps({"bytes": len(_noise), "post": _sth, "said": str(_jh)[:160]}))

# THE SHARP ONE (the owner, Dec 13: "The resolution on the feed images is
# poor"): /s/<id>/poster?w=l, the drawing alone up to 1600 pixels that a card
# rests on whole, kept beside the drawing (never in it) and served by the
# same rules: one row read, kept and asked again with its own ETag, and a
# private drawing's to a stranger is the blank, never a 304.
print("\n7b — THE SHARP ONE")
SHARP = png((255, 140, 0), w=96, h=64)
_d7l = drawing(SMALL["card"])
_d7l["thumbnailLarge"] = data_url(SHARP)
_st7l, _j7l = send(ANA, "/social/posts", {"words": "With its sharp one", "payload": _d7l})
S7L = skribl_of(_j7l.get("post"))
_l1, _st7l_s = heard(ANON, f"/s/{S7L}/poster?w=l")
_whole7l, _path7l, _kept7l = read_whole(_st7l_s), read_by_path(_st7l_s), read_kept(_st7l_s)
_l2 = ask(ANON, f"/s/{S7L}/poster?w=l", _l1[2])
_card7l = ask(ANON, f"/s/{S7L}/poster")
check("?w=l: the sharp one, kept and asked again with its own ETag (not the card's), a 304 on asking again;"
      " the poster itself is still the card",
      _st7l == 200 and kept(_l1, SHARP) and again(_l2, _l1[2]) and kept(_card7l, SMALL["card"])
      and _l1[2] != _card7l[2], json.dumps({"post": _st7l, "sharp": show(_l1), "again": show(_l2), "card": show(_card7l)}))
check("?w=l reads one row: no statement reads the payload, whole or by a JSON path",
      not _whole7l and not _path7l and len(_kept7l) == 1,
      json.dumps({"whole": [x[:160] for x in _whole7l], "by path": len(_path7l), "kept": len(_kept7l)}))
set_visibility(S7L, "private")
_priv7l = ask(ANON, f"/s/{S7L}/poster?w=l", _l1[2])
set_visibility(S7L, "public")
check("?w=l by the same rule: a private drawing's sharp one to a stranger, with its ETag, is the blank, never a 304",
      fallback(_priv7l), json.dumps(show(_priv7l)))
from skribl import read_payload  # noqa: E402
with app.test_request_context("/"):
    _env = ANON.get(f"/api/skribls/{S7}").get_json(silent=True) or {}
    _rp = read_payload(S7) or {}
_env_payload = (_env.get("skribl") if isinstance(_env, dict) else None) or {}
check("in no envelope: the player's GET and Skribl's read_payload leave the small one out, as they leave the card",
      bool(_env_payload) and "thumbnailSmall" not in _env_payload and "thumbnail" not in _env_payload
      and bool(_rp) and "thumbnailSmall" not in _rp and "thumbnail" not in _rp,
      json.dumps({"envelope keys": sorted(_env_payload)[:12], "read_payload keys": sorted(_rp)[:12]}))
with app.app_context():
    db.session.execute(sa.update(Person).where(Person.id == ana_id).values(face_id=S7, face_w=300, face_h=200))
    db.session.commit()
_page = ANON.get(f"/social/p/{_j7.get('post')}").get_data(as_text=True)
_prof = ANON.get("/social/@ana").get_data(as_text=True)
_faces = re.findall(r'<img class="skribl-face-still" src="([^"]+)"', _page)
_big_face = re.search(r'class="prof-face face-ring">.*?<img class="skribl-face-still" src="([^"]+)"', _prof, re.S)
check("the site's faces (48px or less) ask for the small one; the profile's big face for the card",
      bool(_faces) and all(f.endswith(f"/s/{S7}/poster?w=s") for f in _faces) and _big_face is not None
      and _big_face.group(1).endswith(f"/s/{S7}/poster"),
      json.dumps({"post page faces": _faces[:3], "profile face": _big_face.group(1) if _big_face else None}))
# NEVER SOFTER THAN BEFORE: the small card's middle square is 243px, three
# pixels a point for a circle of 81. Read off what sizes a face: every
# --skribl-face-size the site's stylesheet gives, by its rule (the profile's
# own face, which asks for the card, apart), every face with small=true and a
# size of its own in a template, and Skribl's Gallery avatar (34px).
def _css_rules(text):
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    return re.findall(r"([^{}]+)\{([^{}]*)\}", text)


_site_css = (ROOT / "social" / "static" / "social.css").read_text(encoding="utf-8")
_sizes = [(sel.strip()[-60:], float(px)) for sel, body in _css_rules(_site_css)
          for px in re.findall(r"--skribl-face-size:\s*([0-9.]+)px", body)]
_too_big = [x for x in _sizes if x[1] > 81 and "prof-face" not in x[0]]
_tpl_big = []
for _t in list((ROOT / "social" / "templates").rglob("*.html")) + list((ROOT / "skribl" / "templates").rglob("*.html")):
    for _call in re.findall(r"skribl_face\(([^)]*)\)", _t.read_text(encoding="utf-8")):
        _sz = re.search(r"size=(\d+)", _call)
        if "small=true" in _call.replace(" ", "").lower() and _sz and int(_sz.group(1)) > 81:
            _tpl_big.append((_t.name, _call[:80]))
_tav = [float(px) for sel, body in _css_rules((ROOT / "skribl" / "static" / "gallerysection.css").read_text(encoding="utf-8"))
        if re.search(r"\.tavatar\s*$", sel.strip()) for px in re.findall(r"(?:^|;)\s*width:\s*([0-9.]+)px", body)]
check("never softer: every face the site sizes is 81px or less but the profile's own (the card), no face that asks"
      " for the small one has a bigger size of its own, and Skribl's Gallery avatar is 81px or less",
      len(_sizes) > 10 and not _too_big and not _tpl_big and _tav and max(_tav) <= 81,
      json.dumps({"faces read": len(_sizes), "too big": _too_big, "templates": _tpl_big, "gallery avatar": _tav}))
from social.activity import _pic  # noqa: E402
from social.comments import still  # noqa: E402
with app.test_request_context("/"):
    _sq_still, _pan_still = still("abc", {"canvas_w": 300, "canvas_h": 300}), still("abc", {"canvas_w": 4000, "canvas_h": 300})
    _sq_pic, _pan_pic = _pic("abc", {"canvas_w": 300, "canvas_h": 300}, "skribl"), _pic("abc", {"canvas_w": 4000, "canvas_h": 300}, "skribl")
check("a drawn comment's still (48px tall) and an Activity row's picture (50px) ask for the small one where the"
      " drawing has the pixels at three (a square), the card where it has not (a panorama)",
      _sq_still["src"].endswith("/poster?w=s") and _sq_pic["src"].endswith("/poster?w=s")
      and _pan_still["src"].endswith("/poster") and _pan_pic["src"].endswith("/poster"),
      json.dumps({"still": [_sq_still["src"], _pan_still["src"]], "activity": [_sq_pic["src"], _pan_pic["src"]]}))

# ---------------------------------------------------------------------- 8
# THE ANSWERS LINE'S TILE (Draw-backs on Home, the owner's 2, Nov 29): what
# one person added, cut close, which their editor makes as they post a
# draw-back (`thumbnailTile`, lib/postedcard.js tile) and the site keeps
# beside the post (AnswerTile), served at /social/p/<id>/tile by the same
# rule as every preview. Never in Skribl's stored drawing.
print("\n8 — THE ANSWERS LINE'S TILE, BY THE SAME RULE")
from social.models import AnswerTile  # noqa: E402
TILE = png((30, 200, 120), w=16, h=12)


def answer(tile=None, colour="#2ec27e"):
    """An answer on Ana's "hers" (her shape), its strokes its own, with `tile`
    as its thumbnailTile (a picture, or whatever a client may send)."""
    a = drawing(PICS["his"], n=60)
    a["frames"][0]["strokes"] = [dict(p, color=colour) for p in a["frames"][0]["strokes"]]
    if tile is not None:
        a["thumbnailTile"] = tile if not isinstance(tile, bytes) else data_url(tile)
    return a


def kept_tile(post):
    with app.app_context():
        return db.session.execute(sa.select(AnswerTile.picture).join(Post, Post.id == AnswerTile.post_id)
                                  .where(Post.public_id == str(post or ""))).scalar()


_st8, _j8 = send(DEE, "/social/posts", {"words": "", "draw_back": SK["hers:post"], "payload": answer(TILE)})
P8 = _j8.get("post")
with app.test_request_context("/"):
    _rp8 = read_payload(skribl_of(P8)) or {}
with app.app_context():
    _raw8 = db.session.execute(sa.select(SkriblPost.payload_json).where(SkriblPost.public_id == str(skribl_of(P8)))).scalar() or {}
check("kept beside the post: Dee's draw-back keeps its tile (AnswerTile, the picture as sent), and Skribl's stored"
      " drawing has none, as read and as stored",
      _st8 == 200 and kept_tile(P8) == data_url(TILE) and _rp8 and "thumbnailTile" not in _rp8
      and "thumbnailTile" not in _raw8,
      json.dumps({"post": [_st8, str(_j8)[:120]], "kept": (kept_tile(P8) or "")[:40], "read": sorted(_rp8)[:10],
                  "stored": sorted(_raw8)[:12]}))
_plain8 = drawing(PICS["one"], n=40)
_plain8["thumbnailTile"] = data_url(TILE)
_st8p, _j8p = send(ANA, "/social/posts", {"words": "Not a draw-back", "payload": _plain8})
with app.app_context():
    _raw8p = db.session.execute(sa.select(SkriblPost.payload_json)
                                .where(SkriblPost.public_id == str(skribl_of(_j8p.get("post"))))).scalar() or {}
check("a post that is not a draw-back, sent with a tile anyway (anybody's own client may): nothing kept, and"
      " nothing in Skribl's stored drawing", _st8p == 200 and kept_tile(_j8p.get("post")) is None
      and _raw8p and "thumbnailTile" not in _raw8p,
      json.dumps({"post": _st8p, "kept": kept_tile(_j8p.get("post")) is not None, "stored": sorted(_raw8p)[:12]}))
T8 = f"/social/p/{P8}/tile"
_t1 = ask(ANON, T8)
_t2 = ask(ANON, T8, _t1[2])
_tb = ask(BO[0], T8)
check("served by the poster's rule: signed out, kept and asked again, a 304 with its ETag; signed in, the same",
      kept(_t1, TILE) and again(_t2, _t1[2]) and kept(_tb, TILE),
      json.dumps({"signed out": show(_t1), "again": show(_t2), "bo": show(_tb)}))
_st8n, _j8n = send(BO, "/social/posts", {"words": "", "draw_back": SK["hers:post"], "payload": answer()})
_tn = ask(ANON, f"/social/p/{_j8n.get('post')}/tile")
check("a draw-back with no tile (an editor from before): its own drawing's small card, by the poster's own rules",
      _st8n == 200 and kept_tile(_j8n.get("post")) is None and _tn[0] == 302
      and f"/s/{skribl_of(_j8n.get('post'))}/poster" in (_tn[4] or "") and "w=s" in (_tn[4] or ""),
      json.dumps({"post": _st8n, "kept": kept_tile(_j8n.get("post")), "tile": show(_tn)}))
_nd = ask(ANON, f"/social/p/{SK['one:post']}/tile")
check("a post that is not a draw-back has no tile: not found", _nd[0] == 404, json.dumps(show(_nd)))
_send8 = {"an SVG": "data:image/svg+xml;base64," + base64.b64encode(b"<svg/>").decode(),
          "not an image": "data:text/plain;base64,aGVsbG8=", "past its cap": "data:image/png;base64," + "A" * 100_000,
          "a number": 12, "a list": ["x"], "broken base64": "data:image/png;base64,%%%"}
_got8 = {k: send(BO, "/social/posts", {"words": "", "draw_back": SK["hers:post"], "payload": answer(v)})
         for k, v in _send8.items()}
check("what is not a small picture is not kept, and the draw-back still posts (never a 500): an SVG, not an image,"
      " past its cap, a number, a list, broken base64",
      all(st == 200 and kept_tile(j.get("post")) is None for st, j in _got8.values()),
      json.dumps({k: [st, kept_tile(j.get("post")) is not None] for k, (st, j) in _got8.items()}))
_tc0 = ask(CY[0], T8)
_send_block, _ = send(DEE, "/social/@cyd/block", {})
_tc = ask(CY[0], T8, _tc0[2])
check("across a block: shown to Cy before; once Dee blocks him, her tile, even with the ETag he was given, is not"
      " found, never a 304", kept(_tc0, TILE) and _send_block == 200 and _tc[0] == 404,
      json.dumps({"before": show(_tc0), "block": _send_block, "after": show(_tc)}))
with app.app_context():
    db.session.execute(sa.update(Post).where(Post.public_id == str(P8)).values(taken_down_at=utcnow()))
    db.session.commit()
_town, _town2, _tanon = ask(DEE[0], T8), ask(DEE[0], T8, _t1[2]), ask(ANON, T8, _t1[2])
check("Dee's draw-back taken down: to Dee, its maker, the tile kept by nobody, never a 304; signed out, with the"
      " ETag, not found", nobody(_town, TILE) and nobody(_town2, TILE) and _tanon[0] == 404,
      json.dumps({"dee": show(_town), "dee again": show(_town2), "signed out": show(_tanon)}))
with app.app_context():
    _pid8 = db.session.execute(sa.select(Post.id).where(Post.public_id == str(P8))).scalar()
from social.posts import drop_post_hands  # noqa: E402
with app.app_context():
    drop_post_hands(_pid8)
    db.session.commit()
check("gone with its post, in code (posts.drop_post_hands), not left to the cascade", kept_tile(P8) is None,
      json.dumps({"kept": (kept_tile(P8) or "")[:30]}))

# ---------------------------------------------------------------------- 9
# A DRAWING FROM BEFORE (skribl/pictures.py): one posted before its pictures
# were kept has no row. It is made here as one would be: posted now, and its
# row taken away.
print("\n9 — A DRAWING FROM BEFORE, COPIED THE FIRST TIME SOMEBODY WHO MAY SEE IT ASKS")
import logging  # noqa: E402
from skribl import pictures as _pictures  # noqa: E402
import skribl.routes as _skribl_routes  # noqa: E402
import social.posts as _site_posts  # noqa: E402


def from_before(payload):
    """Post `payload` as Ana, then take its kept row away: (skribl id, row id)."""
    st, j = send(ANA, "/social/posts", {"words": "From before", "payload": payload})
    sk = skribl_of(j.get("post"))
    with app.app_context():
        pid = db.session.execute(sa.select(SkriblPost.id).where(SkriblPost.public_id == str(sk))).scalar()
        db.session.execute(sa.delete(SkriblPostPicture).where(SkriblPostPicture.post_id == pid))
        db.session.commit()
    return sk, pid


def inserts(statements):
    return [s for s in statements if s.lstrip().upper().startswith("INSERT") and "skribl_post_pictures" in s]


OLD = {"card": png((200, 90, 40), w=120, h=64), "small": png((200, 90, 40), w=60, h=32)}
O1, O1_ID = from_before(drawing(OLD["card"], small=OLD["small"]))
set_visibility(O1, "private")
_r9, _st_r9 = heard(CY[0], f"/s/{O1}/poster?w=s")
check("refused first: a stranger's ask for a private drawing from before gets the blank; nothing reads its"
      " payload, whole or by a JSON path, and nothing is kept",
      O1 is not None and row_of(O1) is None and fallback(_r9) and not read_whole(_st_r9)
      and not read_by_path(_st_r9) and not inserts(_st_r9),
      json.dumps({"answer": show(_r9), "by path": len(read_by_path(_st_r9)), "kept": len(inserts(_st_r9))}))
set_visibility(O1, "public")
_tag_small = '"' + hashlib.sha1(OLD["small"]).hexdigest() + '"'
_f9, _st_f9 = heard(ANON, f"/s/{O1}/poster?w=s", _tag_small)
_row9 = row_of(O1)
check("its first ask by somebody who may see it: ONE statement reads its two pictures by their JSON paths, none"
      " reads the payload whole, and they are kept as its payload holds them",
      not read_whole(_st_f9) and len(read_by_path(_st_f9)) == 1 and len(inserts(_st_f9)) == 1
      and _row9 is not None and _row9[0] == data_url(OLD["card"]) and _row9[1] == data_url(OLD["small"]),
      json.dumps({"by path": [x[:200] for x in read_by_path(_st_f9)], "kept": len(inserts(_st_f9)),
                  "row": None if _row9 is None else [bool(_row9[0]), bool(_row9[1])]}))
check("...and a browser that kept that picture before gets a 304 on that very ask: the ETag it always had",
      _f9[0] == 304 and _f9[2] == _tag_small and _f9[1] == KEPT and _f9[3] == b"", json.dumps(show(_f9)))
_n9, _st_n9 = heard(ANON, f"/s/{O1}/poster")
check("its next ask is a row like any other: the card, from its row, nothing read by a path and nothing kept again",
      kept(_n9, OLD["card"]) and not read_by_path(_st_n9) and not read_whole(_st_n9) and len(read_kept(_st_n9)) == 1
      and not inserts(_st_n9),
      json.dumps({"answer": show(_n9), "by path": len(read_by_path(_st_n9)), "kept": len(inserts(_st_n9))}))
_bare = drawing(PICS["one"], n=40)
_bare.pop("thumbnail")
O2, O2_ID = from_before(_bare)
_b9, _st_b9 = heard(ANON, f"/s/{O2}/poster")
_rowb = row_of(O2)
_b9b, _st_b9b = heard(ANON, f"/s/{O2}/poster?w=s")
check("a drawing from before with no picture at all: the blank; kept as copied, holding none, so its next ask"
      " (small or not) reads nothing by a path and is the blank again",
      O2 is not None and fallback(_b9) and len(read_by_path(_st_b9)) == 1 and _rowb is not None
      and _rowb[0] is None and _rowb[1] is None and fallback(_b9b) and not read_by_path(_st_b9b),
      json.dumps({"first": show(_b9), "row": None if _rowb is None else list(_rowb), "again": show(_b9b),
                  "by path again": len(read_by_path(_st_b9b))}))
O3, O3_ID = from_before(drawing(OLD["card"]))


class _Heard(logging.Handler):
    def __init__(self):
        super().__init__(logging.WARNING)
        self.said = []

    def emit(self, record):
        self.said.append(record.getMessage())


_log9 = _Heard()
with app.app_context():
    if ENGINE == "sqlite":
        db.session.execute(sa.text("CREATE TRIGGER harness_no_pictures BEFORE INSERT ON skribl_post_pictures"
                                   " BEGIN SELECT RAISE(ABORT, 'refused here'); END"))
    else:
        db.session.execute(sa.text("CREATE FUNCTION harness_no_pictures() RETURNS trigger AS $$ BEGIN"
                                   " RAISE EXCEPTION 'refused here'; END $$ LANGUAGE plpgsql"))
        db.session.execute(sa.text("CREATE TRIGGER harness_no_pictures BEFORE INSERT ON skribl_post_pictures"
                                   " FOR EACH ROW EXECUTE FUNCTION harness_no_pictures()"))
    db.session.commit()
app.extensions.setdefault("skribl", {}).pop("picture_copy_warned", None)
app.logger.addHandler(_log9)
try:
    _w1, _w2 = ask(ANON, f"/s/{O3}/poster"), ask(ANON, f"/s/{O3}/poster")
finally:
    app.logger.removeHandler(_log9)
    with app.app_context():
        db.session.execute(sa.text("DROP TRIGGER harness_no_pictures" + ("" if ENGINE == "sqlite"
                                                                          else " ON skribl_post_pictures")))
        if ENGINE != "sqlite":
            db.session.execute(sa.text("DROP FUNCTION harness_no_pictures()"))
        db.session.commit()
_said9 = [m for m in _log9.said if "could not be kept" in m]
check("a database that will not take the copy: the picture is served all the same, twice, nothing is kept, and"
      " the log says so once",
      kept(_w1, OLD["card"]) and kept(_w2, OLD["card"]) and row_of(O3) is None and len(_said9) == 1,
      json.dumps({"first": show(_w1), "second": show(_w2), "kept": row_of(O3) is not None, "said": _said9}))
# WHERE THE TABLE IS NOT THERE (a host that took this code and has not run the
# revision): taken away for real, and the gate asked again.
with app.app_context():
    db.session.execute(sa.text("DROP TABLE skribl_post_pictures"))
    db.session.commit()
_pictures._ready.clear()
try:
    _st9n, _j9n = send(ANA, "/social/posts", {"words": "No table", "payload": drawing(PICS["five"])})
    O4 = skribl_of(_j9n.get("post"))
    _a9, _st_a9 = heard(ANON, f"/s/{O4}/poster")
    _cards9 = ask(ANON, f"/s/{O4}/card.png")
finally:
    with app.app_context():
        SkriblPostPicture.__table__.create(bind=db.engine)
    _pictures._ready.clear()
# What reads or writes the table, by the statement's own shape: the gate's
# own look at the catalogue (a PRAGMA on SQLite, a bound name on PostgreSQL)
# is not a read of it.
_USES = re.compile(r"\b(?:FROM|JOIN|INTO|UPDATE)\s+\"?skribl_post_pictures\b", re.I)
check("where the table is not there: a drawing posts, and its picture is read by its JSON path as before (one"
      " statement, never the payload whole) and served, the card too; nothing reads or writes the table",
      _st9n == 200 and kept(_a9, PICS["five"]) and kept(_cards9, PICS["five"]) and len(read_by_path(_st_a9)) == 1
      and not read_whole(_st_a9) and not any(_USES.search(x) for x in _st_a9),
      json.dumps({"post": _st9n, "answer": show(_a9), "by path": len(read_by_path(_st_a9)),
                  "used the table": [x[:120] for x in _st_a9 if _USES.search(x)]}))
from skribl import delete_post  # noqa: E402
_sent.clear()
sa.event.listen(sa.engine.Engine, "before_cursor_execute", _listen)
try:
    with app.test_request_context("/"):
        delete_post(O1, require_author=False)
        db.session.commit()
finally:
    sa.event.remove(sa.engine.Engine, "before_cursor_execute", _listen)
_dels = [x.split("WHERE")[0].strip() for x in _sent if x.lstrip().upper().startswith("DELETE")]
_drop_at = [i for i, x in enumerate(_dels) if "skribl_post_pictures" in x]
_post_at = [i for i, x in enumerate(_dels) if re.search(r"FROM skribl_posts\b", x)]
with app.app_context():
    _left9 = db.session.execute(sa.select(sa.func.count()).select_from(SkriblPostPicture)
                                .where(SkriblPostPicture.post_id == O1_ID)).scalar()
check("deleted through Skribl's one door (delete_post): its pictures go in a statement of their own, before the"
      " drawing's row, not left to the cascade; nothing of them is left",
      len(_drop_at) == 1 and len(_post_at) == 1 and _drop_at[0] < _post_at[0] and _left9 == 0,
      json.dumps({"deletes": _dels, "left": _left9}))
_rule9 = [getattr(_skribl_routes, "PICTURE_KEPT", None), getattr(_site_posts, "PICTURE_KEPT", None)]
check("one rule in words: Skribl's poster and the site's two pictures keep by the same Cache-Control",
      _rule9[0] == _rule9[1] == KEPT, json.dumps({"skribl": _rule9[0], "site": _rule9[1]}))

bad = [r for r in results if not r[0]]
print(f"\n{'=' * 62}\n{len(results) - len(bad)}/{len(results)} passed" +
      ("" if not bad else "  FAILURES: " + ", ".join(r[1] for r in bad)))
sys.exit(1 if bad else 0)
