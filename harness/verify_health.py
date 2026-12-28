"""THE DEPLOY'S HEALTH CHECK, /healthz (the owner's "All yes", Nov 29, to an
outside review that found a deploy whose site tables did not come up to date
served on: gunicorn.conf.py logs it and the site's sign-in rests).

Render's Health Check Path, set to /healthz, sends a new deploy traffic only
once it answers 200, and keeps the deploy before it serving until then; and an
instance already serving that answers 503 for 15 seconds loses its traffic,
for 60 is restarted. So the answer has to be right both ways: 503 for a deploy
that would break the site, and 200 for everything else, since a 503 said
wrongly holds back every deploy after it, or pulls the whole demo.

1. A DATABASE BROUGHT UP AS A DEPLOY BRINGS IT UP. Skribl's chain and then the
   site's run on a fresh SQLite file (Render's start command, then
   gunicorn.conf.py's on_starting), and the app is asked through Flask's test
   client. Then the site's chain is put one step behind with alembic's own
   downgrade (a migration that did not run), brought back, stamped with a
   revision this code does not know (a newer deploy's, or what a Render
   rollback leaves), emptied, dropped (tables made from the metadata, as the
   harness and `flask init-db` make them), and the site's tables taken away.
2. WHAT A DEPLOY MEANT TO HAVE. A database that does not answer, with the site
   and without it: 200, saying so (a deploy never gets this far without one,
   since the start command's migration reaches it first, and a serving demo is
   not to be pulled and restarted for a database's restart); the site meant to
   start and not started; the site left out on purpose (SKRIBL_SOCIAL=0). Each
   is an app of its own, in a process of its own, with the test client. And
   eight first asks at once, as gunicorn's eight threads can make them: the
   chain is read once a process, whichever ask reads it.

No browser and no server, so it rides the pull-request smoke job: a broken
/healthz would hold back every deploy. Not pinned here: a package without
social/ (meant is False, as gunicorn.conf.py also asks), which this tree
cannot be without.
"""
import json
import os
import pathlib
import sqlite3
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from assertions import make_check  # noqa: E402

results = []
check = make_check(results)

_tmp = tempfile.mkdtemp(prefix="skribl-health-")
DB = os.path.join(_tmp, "deploy.db")
ENV = dict(os.environ, DATABASE_URL=f"sqlite:///{DB}", SECRET_KEY="harness-health-suite",
           SKRIBL_SOCIAL="1", SKRIBL_RATE_MAX_POSTS="100000", SKRIBL_RATE_MAX_ATTEMPTS="100000")


def alembic(*args, site=True, env=None):
    cmd = [sys.executable, "-m", "alembic"] + (["-c", "social/alembic.ini"] if site else []) + list(args)
    done = subprocess.run(cmd, cwd=ROOT, env=env or ENV, capture_output=True, text=True, timeout=180)
    return done.returncode, ((done.stderr or "") + (done.stdout or "")).strip().splitlines()[-1:] or [""]


def stamped():
    with sqlite3.connect(DB) as con:
        try:
            return sorted(r[0] for r in con.execute("select version_num from social_alembic_version"))
        except sqlite3.OperationalError:
            return None


def db_do(sql, *args):
    with sqlite3.connect(DB) as con:
        con.execute(sql, args)


# ---------------------------------------------------------------------- 1
print("\n1 — A DATABASE BROUGHT UP AS A DEPLOY BRINGS IT UP")
rc_skribl, said_skribl = alembic("upgrade", "head", site=False)
rc_site, said_site = alembic("upgrade", "head")
chains_ran = rc_skribl == 0 and rc_site == 0
check("the instrument: both chains ran on a fresh database, as a deploy runs them", chains_ran,
      f"Skribl's exited {rc_skribl}, the site's {rc_site}"
      + ("" if chains_ran else f": {said_skribl[0][:200]} | {said_site[0][:200]}"))
if not chains_ran:
    bad = [r for r in results if not r[0]]
    print(f"\n{'=' * 62}\n{len(results) - len(bad)}/{len(results)} passed  FAILURES: "
          + ", ".join(r[1] for r in bad))
    raise SystemExit(1)

os.environ.update({k: ENV[k] for k in ("DATABASE_URL", "SECRET_KEY", "SKRIBL_SOCIAL",
                                       "SKRIBL_RATE_MAX_POSTS", "SKRIBL_RATE_MAX_ATTEMPTS")})
from app import app  # noqa: E402
import social  # noqa: E402

client = app.test_client()
HEAD, KNOWN = social._chain()


def ask():
    r = client.get("/healthz")
    return r.status_code, r.get_data(as_text=True), r.headers


st, body, hdr = ask()
check("brought up by the deploy's own two chains, it answers 200 \"ok\"",
      st == 200 and body == "ok\n", f"{st} {body!r} stamped {stamped()} head {HEAD}")
check("...as plain text that no cache keeps (Cache-Control: no-store)",
      hdr.get("Content-Type", "").startswith("text/plain") and hdr.get("Cache-Control") == "no-store",
      f"{hdr.get('Content-Type')!r} {hdr.get('Cache-Control')!r}")

rc, said = alembic("downgrade", "-1")
behind = stamped()
st, body, _ = ask()
check("the site's chain one step behind (alembic's own downgrade: a migration that did not run): "
      "503, \"not up to date\"",
      rc == 0 and behind and HEAD not in behind and st == 503 and "not up to date" in body,
      f"downgrade {rc} stamped {behind}; {st} {body!r}")

rc, said = alembic("upgrade", "head")
st, body, _ = ask()
check("brought up to date again (the next start's migration): 200, with no restart",
      rc == 0 and stamped() == [HEAD] and st == 200, f"upgrade {rc} stamped {stamped()}; {st} {body!r}")

NEWER = "f00dfeedbeef"
with sqlite3.connect(DB) as con:
    SKRIBL_HEAD = con.execute("select version_num from alembic_version").fetchone()[0]
db_do("update social_alembic_version set version_num = ?", NEWER)
st, body, _ = ask()
check("a revision this code does not know (a newer deploy's, or what a Render rollback leaves): 200",
      NEWER not in KNOWN and stamped() == [NEWER] and st == 200, f"stamped {stamped()}; {st} {body!r}")

# A VERSION PUT BACK: the start's own command, over a database a newer version brought up, in both chains.
db_do("update alembic_version set version_num = ?", NEWER)
with sqlite3.connect(DB) as con:
    before_ = con.execute("select name, sql from sqlite_master order by name").fetchall()
starts = [alembic("upgrade", "head", site=s_) for s_ in (False, True)]
with sqlite3.connect(DB) as con:
    after_ = con.execute("select name, sql from sqlite_master order by name").fetchall()
    at_ = [con.execute(f"select version_num from {t}").fetchall() for t in ("alembic_version", "social_alembic_version")]
check("...and this version starts over it: the start's own `alembic upgrade head` has nothing to bring up, says so, and touches nothing, Skribl's chain and the site's",
      [s_[0] for s_ in starts] == [0, 0] and all("a newer version brought it to" in s_[1][0] and NEWER in s_[1][0] for s_ in starts)
      and before_ == after_ and at_ == [[(NEWER,)]] * 2, json.dumps([starts, at_]))
others = [alembic(*a, site=False) for a in (("downgrade", "-1"), ("upgrade", "+1"), ("stamp", "head"))]
check("...and nothing else asked of a revision nobody here knows goes through: a step back, a step on, a stamp",
      all(o[0] != 0 and NEWER in o[1][0] for o in others), json.dumps(others))
db_do("update alembic_version set version_num = ?", SKRIBL_HEAD)
rc, said = alembic("upgrade", "head", site=False)
check("...and at the head it is as it was: nothing to do, nothing said of a newer one", rc == 0 and "newer version" not in said[0], json.dumps([rc, said]))

db_do("delete from social_alembic_version")
st, body, _ = ask()
check("nothing stamped in the site's chain: 503, \"not up to date\"",
      stamped() == [] and st == 503 and "not up to date" in body, f"stamped {stamped()}; {st} {body!r}")

db_do("drop table social_alembic_version")
st, body, _ = ask()
check("no chain at all (tables made from the metadata, as the harness and flask init-db make them): 200",
      stamped() is None and st == 200, f"stamped {stamped()}; {st} {body!r}")

db_do("create table social_alembic_version (version_num varchar(32) not null primary key)")
db_do("insert into social_alembic_version values (?)", HEAD)
db_do("alter table social_people rename to social_people_away")
st, body, _ = ask()
check("the site's tables missing (its chain at the head all the same): 503, \"missing\"",
      stamped() == [HEAD] and st == 503 and "missing" in body, f"stamped {stamped()}; {st} {body!r}")
db_do("alter table social_people_away rename to social_people")

# ---------------------------------------------------------------------- 2
print("\n2 — WHAT A DEPLOY MEANT TO HAVE")
# Each an app of its own: its configuration is read as it is made.
PROBE = r'''
import json, os
if os.environ.get("HEALTH_HIDE_WEBAUTHN") == "1":
    import importlib.util as u
    _find = u.find_spec
    u.find_spec = lambda name, *a, **k: None if name == "webauthn" else _find(name, *a, **k)
from app import app, db
if os.environ.get("HEALTH_MAKE_TABLES") == "1":
    with app.app_context():
        db.create_all()
if os.environ.get("HEALTH_STAMP"):
    import sqlalchemy as sa
    with app.app_context():
        db.session.execute(sa.text("create table social_alembic_version (version_num varchar(32) not null primary key)"))
        db.session.execute(sa.text("insert into social_alembic_version values (:v)"), {"v": os.environ["HEALTH_STAMP"]})
        db.session.commit()
started = app.extensions.get("social") is not None
crowd = None
if os.environ.get("HEALTH_CROWD"):
    import threading
    n = int(os.environ["HEALTH_CROWD"])
    gate, got = threading.Barrier(n), []
    def one():
        c = app.test_client()
        gate.wait()
        got.append(c.get("/healthz").status_code)
    crew = [threading.Thread(target=one) for _ in range(n)]
    for t in crew:
        t.start()
    for t in crew:
        t.join()
    crowd = sorted(got)
r = app.test_client().get("/healthz")
on_its_own = None
if started and os.environ.get("HEALTH_ASK_READY") == "1":
    import social
    try:
        with app.test_request_context("/"):
            on_its_own = list(social.ready())
    except Exception as exc:
        on_its_own = ["raised", type(exc).__name__]
print("HEALTH " + json.dumps([r.status_code, r.get_data(as_text=True), started, on_its_own, crowd]))
'''


def probe(**extra):
    done = subprocess.run([sys.executable, "-c", PROBE], cwd=ROOT, env=dict(ENV, **extra),
                          capture_output=True, text=True, timeout=180)
    line = next((ln for ln in done.stdout.splitlines() if ln.startswith("HEALTH ")), None)
    if line is None:
        return None, (done.stderr or done.stdout or "")[-300:], None, None, None
    return tuple(json.loads(line[len("HEALTH "):]))


_away = os.path.join(_tmp, "a-folder-not-a-database")
os.mkdir(_away)
DEAD = f"sqlite:///{_away}"

st, body, started, on_its_own, _ = probe(DATABASE_URL=DEAD, HEALTH_ASK_READY="1")
check("a database that does not answer: 200, saying so (a serving demo is not pulled and restarted for it)",
      st == 200 and "the database did not answer" in body, f"{st} {body!r} site started {started}")
check("...and social.ready() says so on its own, for a host that asks it",
      on_its_own == [False, "the database did not answer"], f"{on_its_own}")

st, body, started, _, _ = probe(DATABASE_URL=DEAD, SKRIBL_SOCIAL="0")
check("...and with the site left out (SKRIBL_SOCIAL=0) too",
      started is False and st == 200 and "the database did not answer" in body,
      f"{st} {body!r} site started {started}")

st, body, started, _, _ = probe(DATABASE_URL=f"sqlite:///{_tmp}/unstarted.db", HEALTH_MAKE_TABLES="1",
                             HEALTH_HIDE_WEBAUTHN="1")
check("the site meant to start and not started: 503, \"the site did not start\" (the deploy before still has it)",
      started is False and st == 503 and "the site did not start" in body, f"{st} {body!r} site started {started}")

st, body, started, _, _ = probe(DATABASE_URL=f"sqlite:///{_tmp}/left-out.db", HEALTH_MAKE_TABLES="1",
                             SKRIBL_SOCIAL="0")
check("the site left out on purpose (SKRIBL_SOCIAL=0), on a database that answers: 200 \"ok\"",
      started is False and st == 200 and body == "ok\n", f"{st} {body!r} site started {started}")

st, body, started, _, crowd = probe(DATABASE_URL=f"sqlite:///{_tmp}/crowd.db", HEALTH_MAKE_TABLES="1",
                                    HEALTH_STAMP=HEAD, HEALTH_CROWD="8")
check("eight first asks at once (gunicorn's threads, the chain not read yet): each 200, and the next too",
      started is True and crowd == [200] * 8 and st == 200 and body == "ok\n",
      f"the eight {crowd}; the next {st} {body!r}")

bad = [r for r in results if not r[0]]
print(f"\n{'=' * 62}\n{len(results) - len(bad)}/{len(results)} passed" +
      ("" if not bad else "  FAILURES: " + ", ".join(r[1] for r in bad)))
