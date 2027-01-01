"""My own kit: two (or more) requests at once on a tree's own site. race(): the first is stopped (after its nth read of a table, or done and not
committed) and the second let run until it ends or waits for a row. free(): nothing held, random starts."""
import os
os.environ["SKRIBL_SOCIAL_TWO_HANDS"] = os.environ.get("TWO_HANDS", "1")
from lab import *
import re, collections, logging, warnings
logging.disable(logging.CRITICAL); warnings.simplefilter("ignore")
from social.models import Post, Person, Comment
NAME = TREE.rsplit("/", 1)[-1]
NEW = NAME != "reader-base"
HELD = threading.local()
class Stop:
    def __init__(self, when, of="social_posts", nth=1, like=None):
        self.when, self.look, self.nth, self.n = when, re.compile(like or r"\bFROM " + of + r"\b"), nth, 0
        self.there, self.go = threading.Event(), threading.Event()
    def here(self):
        if not self.there.is_set():
            self.there.set(); self.go.wait(15)
def _read(conn, cur, statement, *_):
    at = getattr(HELD, "at", None)
    if at and at.when == "reads" and at.look.search(statement):
        at.n += 1
        if at.n == at.nth: at.here()
def _done(s):
    at = getattr(HELD, "at", None)
    if at and at.when == "done" and not s.in_nested_transaction(): at.here()
with app.app_context():
    ENGINE = db.engine
    sa.event.listen(ENGINE, "after_cursor_execute", _read)
    sa.event.listen(type(db.session()), "before_commit", _done)
def waiting(n=1):
    if not PG: return False
    with ENGINE.connect() as c:
        return c.execute(sa.text("select count(*) from pg_stat_activity where datname = current_database() and pid <> pg_backend_pid() and wait_event_type = 'Lock'")).scalar() >= n
def until(what, secs=8):
    end = time.monotonic() + secs
    while not what():
        if time.monotonic() > end: return False
        time.sleep(.003)
    return True
def race(first, second, when="reads", of="social_posts", nth=1, like=None, secs=8):
    said, stop = [None, None], Stop(when, of, nth, like)
    def run(i, what, at=None):
        HELD.at = at
        try: said[i] = what()
        except Exception as e: said[i] = type(getattr(e, "orig", None) or e).__name__
        finally:
            HELD.at = None
            at and at.there.set()
    one_, two = threading.Thread(target=run, args=(0, first, stop)), threading.Thread(target=run, args=(1, second))
    one_.start(); stop.there.wait(15); two.start()
    until(lambda: not two.is_alive() or waiting(), secs)
    stop.go.set(); one_.join(30); two.join(30)
    return said
def free(acts, spread=.05, seed=0):
    """Each of `acts` begun at a random moment within `spread`."""
    out, go, rnd = [None] * len(acts), threading.Barrier(len(acts)), random.Random(seed)
    lates = [rnd.uniform(0, spread) for _ in acts]
    def run(i):
        go.wait(); time.sleep(lates[i])
        try: out[i] = acts[i]()
        except Exception as e: out[i] = type(getattr(e, "orig", None) or e).__name__
    ts = [threading.Thread(target=run, args=(i,)) for i in range(len(acts))]
    [t.start() for t in ts]; [t.join(60) for t in ts]
    return out
def sql(q, *a):
    with OWN.connect() as c:
        if not PG: c.execute("pragma foreign_keys = on")
        c.execute(q, a)
def clear():
    for t in ("social_comments", "social_posts", "skribl_posts", "skribl_drafts"): sql(f"delete from {t}")
MARK = "#12ab34"
CHANGED = [line(MARK, (.1, .5), (.9, .5)), line(VIOLET, (.1, .9), (.9, .9))]
ADDR = iter(range(1, 60000))
def addr():
    n = next(ADDR); return {"REMOTE_ADDR": f"10.{n // 62500}.{n // 250 % 250}.{n % 250 + 1}"}
def play(sid): return app.test_client().get(f"/api/skribls/{sid}", base_url=BASE, environ_base=addr()).status_code
def takes_down(pid, kind="post"):
    a = Asks(owner)
    with app.test_request_context("/"): token = next(iter(a.h.values()))
    r = a.c.post("/reports/down", data={"kind": kind, "target": pid, "csrf": token, "csrf_token": token}, headers=a.h, base_url=BASE)
    return (r.headers.get("Location") or str(r.status_code)).rpartition("note=")[2]
def save(pid, who=juno, words="Changed", lines=CHANGED, **k): return Asks(who).ask(f"/p/{pid}/edit", {"words": words, "payload": drawing(lines=lines), **k}).status_code
def delete(pid, who=juno): return Asks(who).ask(f"/p/{pid}/delete", {}).status_code
def studio(pid, who=juno): return Asks(who).ask(f"/p/{pid}/studio", {}).status_code
def new(words="A house", who=juno, **k):
    a = Asks(who).post("/posts", {"words": words, "payload": drawing(**k)}); assert a and a.get("ok"), a
    return a["post"]
def loose(who=juno, visibility="unlisted", **k):
    """A drawing of somebody's in no post (or of nobody's: who=None), made through Skribl's own call: (id, key)."""
    from skribl import create_post
    with app.test_request_context("/", base_url=BASE):
        p = drawing(**k); p["visibility"] = visibility
        m = create_post(p, author_id=who[1] if who else None); db.session.commit()
        return m.public_id, m.delete_token
def leaves(who):
    """Somebody deletes their account, as its page does (the passkey's moment aside): 'gone', or why not."""
    from social.accounts import delete_person
    from sqlalchemy import exc
    with app.test_request_context("/", base_url=BASE, environ_base=addr()):
        try: delete_person(db.session, who[0]); db.session.commit(); return "gone"
        except exc.SQLAlchemyError as e: db.session.rollback(); return "503 " + (type(e.orig).__name__ if getattr(e, "orig", None) else type(e).__name__)
        except Exception as e: db.session.rollback(); return "500 " + type(e).__name__
def up():
    return [dict(zip(("id", "newer", "seen", "who", "len"), r)) for r in rows("select public_id, replaced_by, visibility, user_id, length(cast(payload_json as text)) from skribl_posts")]
def tally(title, said):
    print(f"{NAME:12} {title}"); [print(f"      {v:4} {k}") for k, v in said.most_common()]
def bye():
    N.SRV.shutdown()
