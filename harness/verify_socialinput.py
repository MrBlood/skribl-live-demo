"""A MALFORMED DRAWING GETS A NO, NEVER A 500 (an outside review's deeper pass,
Nov 29, its BUG-003 to 006 and 009, each found here first in the code and
then by this suite on the real routes).

The site works out a draw-back or a written-back letter from the drawing a
request sends before Skribl validates anything: where its hand starts, how
long each hand drew, the shape it was drawn on, the two drawings joined. Its
helpers met numbers and shapes no editor sends and raised: a canvasSize that
is not an object, a point's time of 1e999 (JSON's infinity) or of a 400-digit
whole number, a recolour's number past a double, a pause rule that is a list
in a drawing Skribl had stored. Each was a 500, and a traceback in the log,
where a no belongs. Skribl's own posting API did the same for an fps past a
double, and the letters' recipient for a name that is not a string.

1. THROUGH THE REAL ROUTES, EVERY PLACE: every malformed value at every place
   of an answer, drawn back on a Pad drawing and on a Flip (POST
   /social/posts), and written back on a letter (POST /social/letters); each
   answered below 500. And one of each kind at every place of a drawing
   posted on its own, sent as a drawn comment and kept as a face, which go to
   Skribl whole. In process with Flask's test client: two people who follow
   each other, signed in with the site's own cookie and token, the site's
   hourly limits lifted for this process alone.
2. WHAT SKRIBL STORES: drawings its validation accepts with a pause rule that
   is a list or a recolour's number past a double, drawn back on and written
   back on with an answer an editor sends: below 500.
3. A LETTER'S RECIPIENT that is not a name (a number, a list, an object,
   true): "not_friends", as for nobody by that name.
4. SKRIBL'S OWN POSTING API: an fps past a double (a 401-digit whole number)
   is a 400 with the fps message.
5. THE SITE'S BOUND ON A POINT'S TIME IS SKRIBL'S (validation POINT_T_LIMIT):
   a time past it is read as none, as Skribl's own line reads one.

No browser and no server: it rides the pull-request smoke job.
"""
import copy
import hashlib
import hmac
import json
import os
import pathlib
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from assertions import make_check  # noqa: E402

results = []
check = make_check(results)

_tmp = tempfile.mkdtemp(prefix="skribl-input-")
os.environ.update({"DATABASE_URL": f"sqlite:///{_tmp}/input.db", "SECRET_KEY": "harness-input-suite",
                   "SKRIBL_SOCIAL": "1", "SKRIBL_RATE_MAX_POSTS": "1000000",
                   "SKRIBL_RATE_MAX_ATTEMPTS": "1000000"})

from app import app, db  # noqa: E402
import social.security as security  # noqa: E402
from social.models import Follow, Person, new_person_id, utcnow  # noqa: E402

# The site's hourly limits, lifted for this process alone: what is asked here
# is what a route does with a drawing, not how often it may be asked.
for _bucket in list(security.LIMITS):
    security.LIMITS[_bucket] = (10 ** 9, security.LIMITS[_bucket][1])

with app.app_context():
    db.create_all()

BAD = [None, True, False, 0, -1, 10 ** 400, -10 ** 400, 1e308, float("inf"), float("-inf"), float("nan"),
       "", "x", [], [1], [[1]], {}, {"a": 1}]
#: One of each kind, for the routes that hand a drawing to Skribl whole.
KINDS = [None, True, -1, 10 ** 400, 1e308, float("inf"), float("nan"), "x", [], [1], {}, {"a": 1}]


def pt(x, y, t):
    return {"x": x, "y": y, "t": t, "p": 0.5, "color": "#7c5cff", "size": 4}


def page(t0=0):
    return {"strokes": [pt(40, 40, t0), pt(80, 90, t0 + 120), pt(120, 60, t0 + 260)], "strokeGroups": [3],
            "background": {"color": "#101418"},
            "recolors": [{"g": 0, "n": 2, "k": 0, "t": 120, "color": "#ff5c8a"}]}


PAD = {"frames": [page()], "canvasSize": {"cssWidth": 300, "cssHeight": 200}, "pauseMode": "tight",
       "playbackMode": "replay"}
FLIP = {"frames": [page(), page(60)], "canvasSize": {"cssWidth": 300, "cssHeight": 200}, "playbackMode": "flip",
        "fps": 8}


def places(obj, path=()):
    yield path
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield from places(v, path + (k,))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from places(v, path + (i,))


def put(obj, path, value):
    o = copy.deepcopy(obj)
    if not path:
        return value
    cur = o
    for k in path[:-1]:
        cur = cur[k]
    cur[path[-1]] = value
    return o


def answers(base, values=BAD):
    """(label, answer): every malformed value at every place of `base`, and at
    the places an editor may leave out."""
    paths = set(places(base))
    paths |= {(k,) for k in ("canvasSize", "pauseMode", "playbackMode", "fps", "speed", "loop", "under", "beat",
                             "photo", "music", "thumbnail", "thumbnailOwn")}
    paths |= {("frames", 0, k) for k in ("strokes", "strokeGroups", "recolors", "photo", "music", "background")}
    paths |= {("canvasSize", k) for k in ("cssWidth", "cssHeight")}
    for path in sorted(paths, key=lambda p: [str(x) for x in p]):
        for bad in values:
            try:
                yield f"{'/'.join(map(str, path)) or '(the whole drawing)'} = {bad!r}"[:90], put(base, path, bad)
            except (KeyError, IndexError, TypeError):
                continue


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


def send(client, headers, url, body):
    raw = json.dumps(body, allow_nan=True)
    r = client.post(url, data=raw, content_type="application/json", headers=headers)
    try:
        j = r.get_json(silent=True)
    except Exception:  # noqa: BLE001
        j = None
    return r.status_code, (j or {})


ana_id, ana = person("ana", "Ana Ruiz")
theo_id, theo = person("theo", "Theo Park")
with app.app_context():
    db.session.add_all([Follow(follower_id=ana_id, followed_id=theo_id), Follow(follower_id=theo_id, followed_id=ana_id)])
    db.session.commit()
A, AH = signed_in(ana)
T, TH = signed_in(theo)

# ---------------------------------------------------------------------- 1
print("\n1 — THROUGH THE REAL ROUTES, EVERY PLACE")
st_pad, j_pad = send(A, AH, "/social/posts", {"words": "A cat", "payload": PAD})
st_flip, j_flip = send(A, AH, "/social/posts", {"words": "A flip", "payload": FLIP})
st_letter, j_letter = send(A, AH, "/social/letters", {"to": "theo", "payload": PAD})
ok_answer = send(T, TH, "/social/posts", {"draw_back": j_pad.get("post"), "payload": PAD})
ok_back = send(T, TH, "/social/letters", {"written_on": j_letter.get("letter"), "payload": PAD})
check("the instrument: a Pad drawing, a Flip and a letter posted; a good answer drawn back and written back",
      st_pad == 200 and st_flip == 200 and st_letter == 200 and ok_answer[0] == 200 and ok_back[0] == 200,
      f"pad {st_pad} flip {st_flip} letter {st_letter} {j_letter.get('error')}; draw back {ok_answer[0]} "
      f"{ok_answer[1].get('error')}; write back {ok_back[0]} {ok_back[1].get('error')}")

for label, url, key, target, base in (
        ("drawn back on a Pad drawing", "/social/posts", "draw_back", j_pad.get("post"), PAD),
        ("drawn back on a Flip", "/social/posts", "draw_back", j_flip.get("post"), FLIP),
        ("written back on a letter", "/social/letters", "written_on", j_letter.get("letter"), PAD)):
    broke, tried, said = [], 0, {}
    for what, answer in answers(base):
        tried += 1
        st, j = send(T, TH, url, {key: target, "payload": answer})
        said[st] = said.get(st, 0) + 1
        if st >= 500:
            broke.append(f"{what} -> {st}")
    check(f"every malformed answer {label}: below 500 (a no, or a drawing that holds)", tried > 500 and not broke,
          f"{tried} sent, answers {dict(sorted(said.items()))}; {len(broke)} at 500: {broke[:4]}")

for label, url in (("posted on its own", "/social/posts"),
                   ("sent as a drawn comment", f"/social/p/{j_pad.get('post')}/comments"),
                   ("kept as a face", "/social/you/face")):
    broke, tried, said = [], 0, {}
    for what, drawing in answers(PAD, KINDS):
        tried += 1
        st, j = send(T, TH, url, {"words": "" if "comments" in url else "Hi", "payload": drawing})
        said[st] = said.get(st, 0) + 1
        if st >= 500:
            broke.append(f"{what} -> {st}")
    check(f"every malformed drawing {label}: below 500 (one of each kind at every place)",
          tried > 300 and not broke, f"{tried} sent, answers {dict(sorted(said.items()))}; {len(broke)} at 500: {broke[:4]}")

# ---------------------------------------------------------------------- 2
print("\n2 — WHAT SKRIBL STORES")
for label, stored in (("a pause rule that is a list", put(PAD, ("pauseMode",), [])),
                      ("a pause rule that is an object", put(PAD, ("pauseMode",), {"a": 1})),
                      ("a recolour's number past a double", put(PAD, ("frames", 0, "recolors", 0, "k"), 10 ** 400))):
    st, j = send(A, AH, "/social/posts", {"words": "Stored", "payload": stored})
    stl, jl = send(A, AH, "/social/letters", {"to": "theo", "payload": stored})
    back = send(T, TH, "/social/posts", {"draw_back": j.get("post"), "payload": PAD}) if st == 200 else (None, {})
    wrote = send(T, TH, "/social/letters", {"written_on": jl.get("letter"), "payload": PAD}) if stl == 200 else (None, {})
    check(f"a drawing Skribl stores with {label}: kept, then drawn back on and written back on below 500",
          st == 200 and stl == 200 and back[0] is not None and back[0] < 500 and wrote[0] is not None
          and wrote[0] < 500,
          f"posted {st} {j.get('error')}, sent {stl} {jl.get('error')}; drawn back {back[0]} "
          f"{back[1].get('error')}; written back {wrote[0]} {wrote[1].get('error')}")

# ---------------------------------------------------------------------- 3
print("\n3 — A LETTER'S RECIPIENT THAT IS NOT A NAME")
got = {}
for to in (5, ["theo"], {"handle": "theo"}, True, 1e999):
    st, j = send(A, AH, "/social/letters", {"to": to, "payload": PAD})
    got[repr(to)] = (st, j.get("error"))
nobody = send(A, AH, "/social/letters", {"to": "nobody_here", "payload": PAD})
check("a recipient that is a number, a list, an object or true: \"not_friends\", as for nobody by that name",
      all(v == (403, "not_friends") for v in got.values()) and nobody[0] == 403
      and nobody[1].get("error") == "not_friends", f"{got}; nobody {nobody[0]} {nobody[1].get('error')}")

# ---------------------------------------------------------------------- 4
print("\n4 — SKRIBL'S OWN POSTING API")
api = app.test_client()
body = json.dumps(PAD)[:-1] + ', "fps": ' + "1" + "0" * 400 + "}"
r = api.post("/api/skribls", data=body, content_type="application/json")
said = (r.get_json(silent=True) or {}).get("error") or r.get_data(as_text=True)[:80]
good = api.post("/api/skribls", data=json.dumps({**PAD, "fps": 12}), content_type="application/json")
check("an fps past a double (a 401-digit whole number): 400 with the fps message, never a 500",
      r.status_code == 400 and "fps" in str(said) and good.status_code in (200, 201),
      f"{r.status_code} {str(said)[:80]!r}; with fps 12: {good.status_code}")

# ---------------------------------------------------------------------- 5
print("\n5 — THE SITE'S BOUND ON A POINT'S TIME IS SKRIBL'S")
import skribl.validation as V  # noqa: E402
import social.drawback as D  # noqa: E402
bound = getattr(D, "_T_LIMIT", None)
check("the site's bound on a point's time is Skribl's own (validation.POINT_T_LIMIT), and a time past it is none",
      bound == V.POINT_T_LIMIT and D._t({"t": V.POINT_T_LIMIT}) == V.POINT_T_LIMIT
      and D._t({"t": V.POINT_T_LIMIT * 10}) == 0 and D._t({"t": float("inf")}) == 0 and D._t({"t": 10 ** 400}) == 0,
      f"site {bound!r}, Skribl {V.POINT_T_LIMIT!r}")

bad = [r for r in results if not r[0]]
print(f"\n{'=' * 62}\n{len(results) - len(bad)}/{len(results)} passed" +
      ("" if not bad else "  FAILURES: " + ", ".join(r[1] for r in bad)))
