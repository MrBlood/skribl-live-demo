"""A LETTER'S OPEN, TAKE BACK AND DELETE, ONE AT A TIME (an outside review's
deeper pass, Nov 29, its BUG-010 and 011, each made to happen here on
PostgreSQL before anything changed).

Take back read "not opened" and then deleted; an open landing between the two
was deleted with the letter, so a letter its recipient had begun to watch was
taken back anyway. The other way round, the open wrote to a row taken back
meanwhile and answered 500. And two deletes at once, one from each side, each
saw the other's mark unset and left the letter, so a letter both had deleted
stayed, with its drawing.

In process with Flask's test client, two people who follow each other signed
in with the site's own cookie and token.

0. THE MECHANISM, ON ANY DATABASE: what the routes send, compiled for
   PostgreSQL: a take back and a delete read the letter again FOR UPDATE
   before they decide, and an open is one UPDATE that writes only while the
   letter is unopened. (SQLite writes one at a time and leaves FOR UPDATE out,
   so on SQLite this is what can be read.)

ON POSTGRESQL, where SKRIBL_PG_DSN or DATABASE_URL names one (CI's postgres
jobs; here, a cluster started for it), on a database of its own made and
dropped here, each race is made to happen every time, not hoped for: one
request is held at the moment that matters (a hook on the module's own utcnow
or _drop, for that request's thread alone, let go after the other request has
answered or after three seconds, whichever is first), while the other runs
through:

1. TAKE BACK HELD AFTER ITS CHECK, THE OPEN LANDING: never both answered ok.
2. THE OPEN HELD BEFORE ITS WRITE, THE TAKE BACK LANDING: "letter_gone".
3. TWO DELETES AT ONCE, ONE FROM EACH SIDE: the letter and its drawing go.

Without PostgreSQL the races are not run, and it says so (verify_draftrace's
way): on SQLite the third would meet its database's own lock, not this one.
"""
import hashlib
import hmac
import json
import os
import pathlib
import shutil
import sys
import tempfile
import threading
import uuid

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from assertions import make_check  # noqa: E402


NO_PG = None      # why the races are not run here, or None when they are


def _server_dsn():
    for name in ("SKRIBL_PG_DSN", "DATABASE_URL"):
        v = os.environ.get(name) or ""
        if v.startswith(("postgresql://", "postgresql+psycopg://", "postgres://")):
            return v
    return "postgresql://skribl:skribl@127.0.0.1:5432/skribl" if shutil.which("psql") else None


SERVER = _server_dsn()
NAME = "skribl_letterrace_" + uuid.uuid4().hex[:10]
ADMIN = None
DB_URL = None
if not SERVER:
    NO_PG = "no PostgreSQL client here, and neither SKRIBL_PG_DSN nor DATABASE_URL names one"
else:
    try:
        import psycopg
        _plain = SERVER.replace("postgresql+psycopg://", "postgresql://", 1).replace("postgres://", "postgresql://", 1)
        _base, _, _ = _plain.split("?", 1)[0].rpartition("/")
        ADMIN = _base + "/postgres"     # the maintenance database every server has: a database is made from there
        with psycopg.connect(ADMIN, autocommit=True, connect_timeout=5) as _c:
            _c.execute(f'create database "{NAME}"')
        DB_URL = _base.replace("postgresql://", "postgresql+psycopg://", 1) + "/" + NAME
    except Exception as exc:  # noqa: BLE001
        NO_PG = f"PostgreSQL did not answer, or would not make a database: {str(exc).splitlines()[0][:100]}"
if DB_URL is None:
    DB_URL = f"sqlite:///{tempfile.mkdtemp(prefix='skribl-letterrace-')}/race.db"


def _drop_database():
    if ADMIN is None or NO_PG:
        return
    try:
        with psycopg.connect(ADMIN, autocommit=True, connect_timeout=5) as c:
            c.execute(f'drop database if exists "{NAME}" with (force)')
    except Exception:  # noqa: BLE001 -- a database left behind is named for this run, and harmless
        pass


import atexit  # noqa: E402
atexit.register(_drop_database)

os.environ.update({"DATABASE_URL": DB_URL, "SECRET_KEY": "harness-letterrace-suite", "SKRIBL_SOCIAL": "1",
                   "SKRIBL_RATE_MAX_POSTS": "1000000", "SKRIBL_RATE_MAX_ATTEMPTS": "1000000"})

from app import app, db  # noqa: E402
import social.letters as letters  # noqa: E402
import social.security as security  # noqa: E402
from social.models import Follow, Letter, Person, new_person_id, utcnow  # noqa: E402

for _bucket in list(security.LIMITS):
    security.LIMITS[_bucket] = (10 ** 9, security.LIMITS[_bucket][1])

with app.app_context():
    db.create_all()

results = []
check = make_check(results)
HOLD_S = 3.0
PAD = {"frames": [{"strokes": [{"x": 40, "y": 40, "t": 0, "p": 0.5}, {"x": 90, "y": 80, "t": 140, "p": 0.5}],
                   "strokeGroups": [2], "background": {"color": "#101418"}}],
       "canvasSize": {"cssWidth": 300, "cssHeight": 200}}


def person(handle, name):
    with app.app_context():
        p = Person(public_id=new_person_id(), handle=handle, handle_key=handle, display_name=name,
                   user_handle=os.urandom(32), session_gen=1, age_confirmed_at=utcnow())
        db.session.add(p)
        db.session.commit()
        return p.id, p.public_id


def signed_in(public_id):
    sid = "race-" + public_id[-12:]
    with app.test_request_context("/"):
        site = security.site()
        cookie = site.serializer.dumps({"s": sid, "p": public_id, "g": 1})
        token = security._b64(hmac.new(site.key, ("csrf|" + sid).encode(), hashlib.sha256).digest())
    c = app.test_client()
    c.set_cookie(security.COOKIE, cookie)
    return c, {security.CSRF_HEADER: token}


def post(who, url, body=None):
    c, h = who
    r = c.post(url, data=json.dumps(body or {}), content_type="application/json", headers=h)
    return r.status_code, (r.get_json(silent=True) or {}).get("error")


def letter():
    st, _ = None, None
    c, h = ANA
    r = c.post("/social/letters", data=json.dumps({"to": "theo", "payload": PAD}), content_type="application/json",
               headers=h)
    return (r.get_json(silent=True) or {}).get("letter")


def row_of(public_id):
    with app.app_context():
        r = db.session.execute(db.select(Letter).where(Letter.public_id == public_id)).scalar_one_or_none()
        return None if r is None else {"opened": r.opened_at is not None, "sender_gone": r.sender_deleted_at is not None,
                                       "recipient_gone": r.recipient_deleted_at is not None, "skribl": r.skribl_id}


def drawing_there(skribl_id):
    """Whether the letter's drawing is still stored (asked of Skribl's table:
    a letter's drawing is its two's alone, so no reader outside sees it)."""
    with app.app_context():
        return db.session.execute(db.text("select 1 from skribl_posts where public_id = :p"),
                                  {"p": skribl_id}).first() is not None


class Hold:
    """Holds one thread at a hook until `let_go` is set, or HOLD_S passes."""

    def __init__(self):
        self.thread, self.reached, self.let_go, self.timed_out = None, threading.Event(), threading.Event(), False

    def __call__(self):
        if threading.current_thread() is self.thread and not self.reached.is_set():
            self.reached.set()
            self.timed_out = not self.let_go.wait(HOLD_S)


def run_held(target, hold):
    out = {}
    t = threading.Thread(target=lambda: out.setdefault("r", target()))
    hold.thread = t
    t.start()
    return t, out


ana_id, ana_pub = person("ana", "Ana Ruiz")
theo_id, theo_pub = person("theo", "Theo Park")
with app.app_context():
    db.session.add_all([Follow(follower_id=ana_id, followed_id=theo_id), Follow(follower_id=theo_id, followed_id=ana_id)])
    db.session.commit()
ANA, THEO = signed_in(ana_pub), signed_in(theo_pub)

real_utcnow, real_drop = letters.utcnow, letters._drop

# ---------------------------------------------------------------------- 0
print("\n0 — THE MECHANISM, ON ANY DATABASE")
import sqlalchemy as sa  # noqa: E402
from sqlalchemy.dialects import postgresql  # noqa: E402
from sqlalchemy.orm import Session  # noqa: E402
sent = []


@sa.event.listens_for(Session, "do_orm_execute")
def _seen(state):
    try:
        sent.append(str(state.statement.compile(dialect=postgresql.dialect())))
    except Exception:  # noqa: BLE001 -- a statement PostgreSQL's compiler can't spell is not one of these
        pass


def letters_sql(what):
    return [s for s in sent if "social_letters" in s and s.lstrip().upper().startswith(what)]


sent.clear()
lid0 = letter()
took0 = post(ANA, f"/social/letters/{lid0}/take-back")
check("a take back reads the letter again FOR UPDATE before it decides (as PostgreSQL is sent it), and takes it back",
      took0 == (200, None) and any("FOR UPDATE" in s for s in letters_sql("SELECT")),
      f"take back {took0}; FOR UPDATE among its reads of the letter: {any('FOR UPDATE' in s for s in letters_sql('SELECT'))}")
lid0 = letter()
sent.clear()
gone0 = post(ANA, f"/social/letters/{lid0}/delete")
check("a delete reads the letter again FOR UPDATE before it sets its mark",
      gone0 == (200, None) and any("FOR UPDATE" in s for s in letters_sql("SELECT")),
      f"delete {gone0}; FOR UPDATE among its reads: {any('FOR UPDATE' in s for s in letters_sql('SELECT'))}")
sent.clear()
opened0 = post(THEO, f"/social/letters/{lid0}/open")
writes = letters_sql("UPDATE")
check("an open is one UPDATE that writes only while the letter is unopened",
      opened0 == (200, None) and any("opened_at IS NULL" in s for s in writes),
      f"open {opened0}; its writes: {[s[:140] for s in writes][:2]}")
sa.event.remove(Session, "do_orm_execute", _seen)

if NO_PG:
    print(f"  (the races are not run here: {NO_PG}; CI's postgres jobs run them)")
    bad = [r for r in results if not r[0]]
    print(f"\n{'=' * 62}\n{len(results) - len(bad)}/{len(results)} passed" +
          ("" if not bad else "  FAILURES: " + ", ".join(r[1] for r in bad)))
    raise SystemExit(0)

# ---------------------------------------------------------------------- 1
print("\n1 — TAKE BACK HELD AFTER ITS CHECK, THE OPEN LANDING")
lid = letter()
hold = Hold()
letters._drop = lambda row: (hold(), real_drop(row))[1]
try:
    t, out = run_held(lambda: post(ANA, f"/social/letters/{lid}/take-back"), hold)
    hold.reached.wait(HOLD_S + 2)
    opened = post(THEO, f"/social/letters/{lid}/open")
    hold.let_go.set()
    t.join(15)
finally:
    letters._drop = real_drop
took = out.get("r")
after = row_of(lid)
check("the instrument: a letter sent, and the take back held where it had checked \"not opened\"",
      bool(lid) and hold.reached.is_set(), f"letter {lid}; held {hold.reached.is_set()}")
check("an open and a take back of one letter at once: never both answered ok (a letter its recipient began to watch is"
      " never taken back)",
      not (took == (200, None) and opened == (200, None)) and took is not None and took[0] < 500 and opened[0] < 500,
      f"take back {took}, open {opened}; the letter after: {after}")

# ---------------------------------------------------------------------- 2
print("\n2 — THE OPEN HELD BEFORE ITS WRITE, THE TAKE BACK LANDING")
lid = letter()
hold = Hold()
letters.utcnow = lambda: (hold(), real_utcnow())[1]
try:
    t, out = run_held(lambda: post(THEO, f"/social/letters/{lid}/open"), hold)
    hold.reached.wait(HOLD_S + 2)
    took = post(ANA, f"/social/letters/{lid}/take-back")
    hold.let_go.set()
    t.join(15)
finally:
    letters.utcnow = real_utcnow
opened = out.get("r")
check("the instrument: the open held where it had read \"not opened\"", hold.reached.is_set(), f"held {hold.reached.is_set()}")
check("an open that read the letter before it was taken back: \"letter_gone\", as it is, never a 500 or the site's"
      " resting 503 (the write to a row taken back raised, and read as the database down)",
      opened == (404, "letter_gone") and took == (200, None),
      f"open {opened}, take back {took}; the letter after: {row_of(lid)}")

# ---------------------------------------------------------------------- 3
print("\n3 — TWO DELETES AT ONCE, ONE FROM EACH SIDE")
lid = letter()
sk = row_of(lid)["skribl"]
there_before = drawing_there(sk)
both = threading.Barrier(2, timeout=HOLD_S)
mine = {}


def at_barrier():
    if threading.current_thread() in mine.values():
        try:
            both.wait()
        except threading.BrokenBarrierError:
            pass
    return real_utcnow()


letters.utcnow = at_barrier
try:
    outs = {}
    ta = threading.Thread(target=lambda: outs.setdefault("ana", post(ANA, f"/social/letters/{lid}/delete")))
    tt = threading.Thread(target=lambda: outs.setdefault("theo", post(THEO, f"/social/letters/{lid}/delete")))
    mine.update(ana=ta, theo=tt)
    ta.start(); tt.start(); ta.join(15); tt.join(15)
finally:
    letters.utcnow = real_utcnow
left = row_of(lid)
check("two deletes at once, one from each side: both answered ok, and the letter and its drawing go",
      there_before and outs.get("ana") == (200, None) and outs.get("theo") == (200, None) and left is None
      and not drawing_there(sk),
      f"answers {outs}; the letter after: {left}; its drawing there before {there_before}, after {drawing_there(sk)}")

bad = [r for r in results if not r[0]]
print(f"\n{'=' * 62}\n{len(results) - len(bad)}/{len(results)} passed" +
      ("" if not bad else "  FAILURES: " + ", ".join(r[1] for r in bad)))
