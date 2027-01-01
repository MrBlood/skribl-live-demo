"""TWO TABS, ONE POST: whichever is pressed first is done before the next one looks (Jan 1; the cold read of the songs' work, which
found the worst of it; DECISIONS.md, "Two tabs, one post").

A change to a posted drawing makes a new version and empties the one before it (skribl.replace_post). So whoever had read which drawing a
post has a moment earlier was holding what was about to be an old one. Saved in one tab and sent Back to the Studio in another, a change was
in neither the draft nor the post; a post taken back left the changed drawing up; one taken down by an admin left it up too.

   1. EVERY TWO OF THEM, EACH OF THE TWO FIRST: a change, Delete, Back to your Studio, Describe it, an admin's Take it down, a play and
      somebody drawing back (two hands), on one post of Juno's. One is stopped where it matters and the other let run as far as it can:
      stopped as soon as it has read the post (so the other overtakes it), and stopped with everything done and nothing committed (so the other
      meets it). Then what is left is read: no answer that was not true, nothing left up in no post, nobody refused for somebody else's sake.
      An older drawing posted as it is deleted; and a change on its way from a slow phone, which holds nobody up.
   2. A HOST WITH NO ROW OF ITS OWN: a change beside another, a delete, Back to the Studio, a link made private, a wrap, a description, a play
      and a report.
   3. TWO CHANGES, ONE AFTER THE OTHER, as somebody presses Play: nobody waits for each other in a ring. And the minute of a deploy, with the version before this one counting plays.
   4. A CHANGE THAT IS REFUSED CHANGES NOTHING; and a page that was open from before one is told so.

ON POSTGRESQL, where DATABASE_URL names one: SQLite has one writer, so 1 to 3 never happen there, and say so. Each is made to happen, not
hoped for: the one stopped goes on as soon as the other has finished or is waiting for a row (pg_stat_activity says which).
A site of its own (harness/namesite.py). ATONCE_ONLY=<n>[,<m>] runs those parts.
"""
import http.client
import json
import os
import re
import threading
import time

os.environ["SKRIBL_SOCIAL_TWO_HANDS"] = "1"

from namesite import app, Asks, BASE, cookie, db, drawing, juno, line, OWN, owner, person, RED, Rows, sa, security, SRV, VIOLET  # noqa: E402
from social.models import Post  # noqa: E402
from skribl.models import SkriblPost  # noqa: E402

R = Rows("ATONCE", __file__)
part, check = R.part, R.check
PG = OWN.url.startswith("postgres")
kit = person("kit", "Kit Vale")
MARK = "#12ab34"      # (the color only a change has)
CHANGED = [line(MARK, (.1, .5), (.9, .5)), line(VIOLET, (.1, .9), (.9, .9))]


# ---- one of them stopped, and the other let run ----------------------------------

class Stop:
    """Where a request stops: `reads`, as soon as it has read `of` (a table) for the first time; or `done`, as it is about to commit."""
    def __init__(self, when, of="social_posts"):
        self.when, self.look = when, re.compile(r"\bFROM " + of + r"\b")
        self.there, self.go, self.hit = threading.Event(), threading.Event(), 0

    def here(self):
        if not self.there.is_set():
            self.there.set()
            self.go.wait(15)


HELD = threading.local()


def _read(conn, cur, statement, *_):
    at = getattr(HELD, "at", None)
    if at and at.when == "reads" and statement.startswith("SELECT") and at.look.search(statement):
        at.here()


def _done(s):
    at = getattr(HELD, "at", None)
    if at and at.when == "done" and not s.in_nested_transaction():
        at.here()


with app.app_context():
    ENGINE = db.engine
    sa.event.listen(ENGINE, "after_cursor_execute", _read)
    sa.event.listen(type(db.session()), "before_commit", _done)


def waiting(of="wait_event_type = 'Lock'"):
    """Whether one of this database's requests is waiting for a row somebody has."""
    with ENGINE.connect() as c:
        return c.execute(sa.text(f"select count(*) from pg_stat_activity where datname = current_database() and pid <> pg_backend_pid() and {of}")).scalar() >= 1


def until(what, secs=10):
    end = time.monotonic() + secs
    while not what():
        if time.monotonic() > end:
            return False
        time.sleep(.004)
    return True


def race(first, second, when, of="social_posts"):
    """`first` stopped where `when` says, `second` let run until it has finished or waits for a row, and then both to their ends: what each said."""
    said, stop = [None, None], Stop(when, of)

    def run(i, what, at=None):
        HELD.at = at
        try:
            said[i] = what()
        except Exception as e:  # noqa: BLE001 -- said in its row
            said[i] = type(getattr(e, "orig", None) or e).__name__
        finally:
            HELD.at = None
            at and at.there.set()
    one, two = threading.Thread(target=run, args=(0, first, stop)), threading.Thread(target=run, args=(1, second))
    one.start()
    stop.there.wait(15)
    two.start()
    until(lambda: not two.is_alive() or waiting())
    stop.go.set()
    one.join(20)
    two.join(20)
    return said


# ---- what there is afterwards ------------------------------------------------------

def rows(sql, *a):
    with OWN.connect() as c:
        return c.execute(sql, a).fetchall()


def clear():
    for t in ("social_posts", "skribl_posts", "skribl_drafts"):
        rows_gone(t)


def rows_gone(table):
    with OWN.connect() as c:
        c.execute(f"delete from {table}")


def left():
    """Everything that is left, the drawings as {id: what matters of each}."""
    d = {r[0]: {"newer": r[1], "seen": r[2], "plays": r[3], "told": r[4], "marked": MARK in r[5], "empty": len(r[5]) < 10, "counted": r[6], "reports": r[7], "wrapped": '"wrap"' in r[5]}
         for r in rows("select public_id, replaced_by, visibility, views_total, told, cast(payload_json as text), "
                       "(select count(*) from skribl_views v where v.post_id = p.id), (select count(*) from skribl_reports r where r.post_id = p.id) from skribl_posts p")}
    posts = [dict(zip(("id", "drawing", "words", "down", "on"), r)) for r in rows("select public_id, skribl_id, words, taken_down_at is not null, drawn_on_skribl_id from social_posts")]
    return d, posts, [r[0] for r in rows("select cast(payload_json as text) from skribl_drafts")]


ADDR = iter(range(1, 60000))


def plays(sid):
    """Somebody presses Play, from an address of their own."""
    n = next(ADDR)
    return app.test_client().get(f"/api/skribls/{sid}", base_url=BASE, environ_base={"REMOTE_ADDR": f"10.{n // 62500}.{n // 250 % 250}.{n % 250 + 1}"}).status_code


def takes_down(pid):
    a = Asks(owner)
    with app.test_request_context("/"):
        token = next(iter(a.h.values()))
    r = a.c.post("/reports/down", data={"kind": "post", "target": pid, "csrf": token, "csrf_token": token}, headers=a.h, base_url=BASE)
    return {"down": 200, "gone": 404}.get((r.headers.get("Location") or "").rpartition("note=")[2], r.status_code)


#: Each of them, done to a post of Juno's and the drawing it has: what it answers, 200 for a yes.
DOES = {
    "save": lambda pid, sid: Asks(juno).ask(f"/p/{pid}/edit", {"words": "Changed", "payload": drawing(lines=CHANGED)}).status_code,
    "delete": lambda pid, sid: Asks(juno).ask(f"/p/{pid}/delete", {}).status_code,
    "studio": lambda pid, sid: Asks(juno).ask(f"/p/{pid}/studio", {}).status_code,
    "describe": lambda pid, sid: Asks(juno).ask(f"/p/{pid}/told", {"told": "A small house"}).status_code,
    "take down": lambda pid, sid: takes_down(pid),
    "play": lambda pid, sid: plays(sid),
    "draw back": lambda pid, sid: Asks(kit).ask("/posts", {"words": "", "draw_back": pid, "payload": drawing(lines=[line(RED, (.2, .2), (.8, .2))])}).status_code,
}
YES = (200,)


def rightly(it, other, done):
    """The no that is true of `it`, where `other` was done beside it (`done`): gone where it has gone, taken down where it was; and a play of a drawing that was changed is sent on."""
    if not done:
        return ()
    gone = ("delete", "studio") + (("take down",) if it in ("play", "draw back") else ())
    return (404,) if other in gone else (403,) if other == "take down" else (302,) if (it, other) == ("play", "save") else ()


#: ATONCE_OF=save,studio asks those alone (calibration), of part 1's and of part 2's.
OF = set(filter(None, os.environ.get("ATONCE_OF", "").split(",")))
DOES_ALL, DOES = DOES, {k: v for k, v in DOES.items() if not OF or k in OF}


def untrue(names, said):
    """What is wrong with what is left after two of them, in a few words each; [] where nothing is."""
    d, posts, drafts = left()
    ok = {n: [s for m, s in zip(names, said) if m == n and s in YES] for n in names}
    his = [p for p in posts if p["on"] is not None or p["words"] == ""]
    hers = [p for p in posts if p not in his]
    now = d.get(hers[0]["drawing"]) if hers else None
    bad = [f"{names[i]} answered {said[i]}" for i in (0, 1) if said[i] not in YES and said[i] not in rightly(names[i], names[1 - i], said[1 - i] in YES)]
    loose = [k for k, v in d.items() if (not v["newer"] or not v["empty"]) and k not in {p["drawing"] for p in posts} | {p["on"] for p in posts}]
    loose and bad.append(f"a drawing left in no post: {len(loose)}")
    hers and (now is None or now["newer"]) and bad.append("the post has no drawing, or an old one")
    if ok.get("save"):
        if hers:
            now and not now["marked"] and bad.append("saved, and the post has the drawing it had")
            hers[0]["words"] != "Changed" and bad.append("saved, and the post has the words it had")
        elif not ok.get("delete"):
            any(MARK in x for x in drafts) or bad.append("SAVED, AND THE CHANGE IS " + ("IN NO DRAFT" if any(v["marked"] for v in d.values()) else "NOWHERE"))
    (ok.get("delete") or ok.get("studio")) and hers and bad.append("gone, and the post is there")
    if ok.get("studio"):
        len(drafts) == 1 or bad.append(f"back in the Studio, and {len(drafts)} drafts")
        len(ok["studio"]) + len(ok.get("delete", [])) == 1 or bad.append("gone twice")
    elif drafts:
        bad.append("a draft nobody was told of")
    ok.get("take down") and hers and not (hers[0]["down"] and now and now["seen"] == "withheld") and bad.append("taken down, and its drawing is up")
    if ok.get("describe"):
        hers and now and now["told"] != "A small house" and bad.append("described, and it has no words")
        drafts and not any("A small house" in x for x in drafts) and bad.append("described, and the draft has no words")
    if hers and now and "play" in names:
        now["plays"] == now["counted"] == len(ok["play"]) or bad.append(f"played {len(ok['play'])} times, and it says {now['plays']}, with {now['counted']} for Hot")
    for p in his:
        p["on"] is not None and (d.get(p["on"]) is None or d[p["on"]]["empty"]) and bad.append("drawn back on, and the drawing it answers is empty")
    return bad


# ---- Skribl's own calls, as a host makes them ----------------------------------------

def host(what):
    """One call of Skribl's in a request of its own, and the host's commit: True, or why not."""
    from skribl import SkriblNotFound, SkriblRefused
    n = next(ADDR)
    with app.test_request_context("/", base_url=BASE, environ_base={"REMOTE_ADDR": f"10.9.{n // 250 % 250}.{n % 250 + 1}"}):
        try:
            what()
            db.session.commit()
            return True
        except SkriblNotFound:
            db.session.rollback()
            return "gone"
        except SkriblRefused as e:
            db.session.rollback()
            return e.message
        except Exception:
            db.session.rollback()
            raise


def loose(**who):
    """A drawing of Juno's in no post, or of nobody's (with its key)."""
    from skribl import create_post
    got = []
    host(lambda: got.append(create_post(drawing(), author_id=who.get("by", juno[1]))))
    return got[0].public_id, got[0].delete_token


MINE = {"author_id": juno[1]}


@part(1)
def _():
    if not PG:
        check("every two of them at once: SQLite has one writer, so there is no such moment (the postgresql lane asks it)", True)
        return
    wrong, met, t0 = {}, 0, time.time()
    goes = [(a, b, when, answered) for answered in (False, True) for a in DOES for b in DOES for when in ("reads", "done") if not answered or "save" in (a, b)]
    for a, b, when, answered in goes:
        clear()
        pid = Asks(juno).post("/posts", {"words": "A house", "payload": drawing()})["post"]
        sid = rows("select skribl_id from social_posts where public_id = ?", pid)[0][0]
        if answered:      # (so a change keeps the version before it whole, and nothing of it is found by its being empty)
            DOES_ALL["draw back"](pid, sid)
        said = race(lambda: DOES[a](pid, sid), lambda: DOES[b](pid, sid), when, "skribl_posts" if a == "play" else "social_posts")
        met += all(s in YES for s in said)
        bad = untrue((a, b), said)
        if bad:
            wrong[f"{a}, then {b} ({'overtaken' if when == 'reads' else 'met'}{', drawn back on' if answered else ''})"] = bad
    clear()
    of = lambda *names: {k: v for k, v in wrong.items() if any(n in k for n in names)}      # noqa: E731
    say = lambda w: json.dumps(w, ensure_ascii=False)[:900]      # noqa: E731
    check(f"every two of the seven, each first, each stopped at two moments, and the change beside each once more on a post somebody has drawn back on ({len(goes)} goes, both done in {met}): nobody is refused because of somebody else, and nobody is told anything untrue", (bool(OF) or (len(goes) == 124 and met > 60)) and not wrong, say(wrong))
    check("a change and Back to your Studio: whichever is first, what was saved is in the draft", not {k: v for k, v in of("studio").items() if "save" in k}, say(of("studio")))
    check("a change and Delete: nothing of the drawing is left up", not {k: v for k, v in of("delete").items() if "save" in k}, say(of("delete")))
    check("a change and an admin's Take it down: what is hidden is the drawing the post has", not {k: v for k, v in of("take down").items() if "save" in k}, say(of("take down")))
    check("a play is counted once, in the total and for Hot, on the drawing as it is now", not {k: v for k, v in wrong.items() if any("played" in x for x in v)}, say(of("play")))
    check("somebody draws back as it is being changed: the drawing they answered is there under theirs", not of("draw back"), say(of("draw back")))
    check("two of the same: a post goes to the Studio once, and is deleted once", not {k: v for k, v in wrong.items() if k.startswith(("studio, then studio", "delete, then delete", "studio, then delete", "delete, then studio"))}, say(of("studio", "delete")))
    print(f"      ({time.time() - t0:.0f}s)")
    if OF and "older" not in OF:
        return
    bad = {}
    for first in (True, False):
        for when in ("reads", "done"):
            clear()
            sid, _key = loose()
            posts = lambda: Asks(juno).ask("/posts", {"words": "An older one", "skribl": sid}).status_code      # noqa: E731
            goes = lambda: Asks(juno).ask(f"/b/{sid}/delete", {}).status_code      # noqa: E731
            said = race(posts, goes, when, "skribl_posts") if first else race(goes, posts, when)[::-1]
            d, have, _ = left()
            if sorted(said) != [200, 404] or len(d) != len(have) or len(have) != (said[0] == 200):
                bad[f"{'posted' if first else 'deleted'} first ({when})"] = [said, len(d), len(have)]
    clear()
    check("one of your older drawings posted in one tab as it is deleted in another: one of the two is done, and no post is left with no drawing", not bad, json.dumps(bad))

    pid = Asks(juno).post("/posts", {"words": "A house", "payload": drawing()})["post"]
    raw, said = json.dumps({"words": "Changed", "payload": drawing(lines=CHANGED)}).encode(), {}
    slow = http.client.HTTPConnection("localhost", SRV.server_port, timeout=20)
    slow.request("POST", f"/p/{pid}/edit", headers={"Content-Type": "application/json", "Content-Length": str(len(raw)), "Cookie": f"{security.COOKIE}={cookie(juno)}", **Asks(juno).h})
    slow.send(raw[:2000])
    until(lambda: waiting(of="state = 'idle in transaction'"), 5)      # (it knows who is asking, and waits for the rest of it)
    t2 = threading.Thread(target=lambda: said.update(described=DOES_ALL["describe"](pid, None)))
    t2.start()
    t2.join(3)
    meanwhile = dict(said)
    slow.send(raw[2000:])
    said["change"] = slow.getresponse().status
    t2.join(10)
    clear()
    check("a change that is still on its way from a slow phone holds nobody up", meanwhile == {"described": 200} and said.get("change") == 200, json.dumps([meanwhile, said]))


@part(2)
def _():
    from skribl import delete_post, describe_drawing, draft_from_post, replace_post, set_post_visibility
    from skribl.wrapping import set_post_wrap
    from skribl.views import count_play
    if not PG:
        check("a host with no row of its own: SQLite has one writer, so there is no such moment (the postgresql lane asks it)", True)
        return
    card = drawing()["thumbnail"]

    r = app.test_client()
    token = re.search(r"skribl_csrf=([^;]+)", " ".join(r.get("/skribl-pad", base_url=BASE).headers.getlist("Set-Cookie"))).group(1)

    def reports(sid):
        n = next(ADDR)
        a = r.post(f"/api/skribls/{sid}/report", json={"reason": "spam"}, headers={"X-Skribl-CSRF": token}, base_url=BASE, environ_base={"REMOTE_ADDR": f"10.8.{n // 250 % 250}.{n % 250 + 1}"})
        return True if a.status_code == 202 else a.status_code

    def back(sid):
        """Back to the Studio, as a host with no row of its own does it, its page having read the drawing already: the draft, and then the drawing let go."""
        read = db.session.query(SkriblPost).filter_by(public_id=sid).one()
        draft_from_post(sid, juno[1])
        delete_post(sid, **MINE)
        return read      # (held on to until now, as a page that shows it does)

    calls = {
        "back to the Studio": lambda sid: host(lambda: back(sid)),
        "another change": lambda sid: host(lambda: replace_post(sid, {**drawing(lines=CHANGED), "title": "Another"}, **MINE)),
        "a delete": lambda sid: host(lambda: delete_post(sid, **MINE)),
        "its link made private": lambda sid: host(lambda: set_post_visibility(sid, "private", **MINE)),
        "a wrap": lambda sid: host(lambda: set_post_wrap(sid, {"at": 25}, card, **MINE)),
        "a description": lambda sid: host(lambda: describe_drawing(sid, "A small house", **MINE)),
        "a play": lambda sid: host(lambda: count_play(sid)),
        "a report": lambda sid: reports(sid),
    }
    calls_all, calls = calls, {k: v for k, v in calls.items() if not OF or k in OF}
    wrong, said_ = {}, {}
    for name, call in calls.items():
        for first in (True, False):
            for when in ("reads", "done"):
                clear()
                sid, _key = loose()
                saves = lambda: host(lambda: replace_post(sid, {**drawing(lines=CHANGED), "title": "The change"}, **MINE))      # noqa: E731
                other = lambda: call(sid)      # noqa: E731
                said = race(saves, other, when, "skribl_posts") if first else race(other, saves, when, "skribl_posts")[::-1]
                saved, done = said
                d, _posts, drafts = left()
                new = [v for v in d.values() if not v["newer"]]
                at = f"{'the change, then ' + name if first else name + ', then the change'} ({'overtaken' if when == 'reads' else 'met'})"
                said_[at] = said
                bad = []
                if not (saved is True or saved == "gone" and name in ("a delete", "another change", "back to the Studio")):
                    bad.append(f"the change: {saved}")
                if name == "back to the Studio":
                    (done is True and not d and len(drafts) == 1 and (MARK in drafts[0]) == (saved is True)) or bad.append(f"back in the Studio ({done}) with the change ({saved}): {[MARK in x for x in drafts]}, and {len(d)} of it left")
                elif name == "a delete":
                    done is True and d and bad.append(f"deleted, and {len(d)} of it left")
                elif len(new) != 1:
                    bad.append(f"{len(new)} newest versions")
                elif saved is True and not new[0]["marked"]:
                    bad.append("saved, and it is as it was")
                elif name == "its link made private" and not (done is True and new[0]["seen"] == "private"):
                    bad.append(f"made private ({done}), and it is {new[0]['seen']}")
                elif name == "a wrap" and not (done is True if first == (when == "reads") else "changed since" in str(done)):
                    bad.append(f"the wrap, {'before' if first == (when == 'reads') else 'after'} the change: {done}")      # (before it, it is the change's to keep or not, as the last one saved)
                elif name == "a description" and not (new[0]["told"] == "A small house" if done is True else done == "gone"):
                    bad.append(f"described ({done}), and it says {new[0]['told']}")
                elif name == "a play" and not (done is True and new[0]["plays"] == new[0]["counted"] == 1):
                    bad.append(f"played ({done}), and it says {new[0]['plays']}, with {new[0]['counted']} for Hot")
                elif name == "a report" and not (done is True and new[0]["reports"] == 1):
                    bad.append(f"reported ({done}), and {new[0]['reports']} on the one there is")
                elif name == "another change" and done is not True and done != "gone":
                    bad.append(f"the other: {done}")
                if bad:
                    wrong[at] = bad
    clear()
    sid, _key = loose()
    said = race(lambda: calls_all["a wrap"](sid), lambda: calls_all["back to the Studio"](sid), "done", "skribl_posts")
    kept = [json.loads(x).get("wrap") for x in left()[2]]
    clear()
    check("a wrap saved in the moment it goes back to the Studio is in the draft", said == [True, True] and kept == [{"at": 25}], json.dumps([said, kept]))
    check(f"a change beside each of eight other things, each of the two first, at two moments ({len(said_)} goes): each is done to the drawing as it is then, or told that it has changed", len(said_) == 4 * len(calls) and not wrong, json.dumps(wrong, ensure_ascii=False)[:1200])
    check("...and every one of them was done in some order, so none of it is a refusal that looks like a pass", {n for n in calls if any(n in k and v == [True, True] for k, v in said_.items())} == set(calls), json.dumps({k: [str(x) for x in v] for k, v in said_.items() if v != [True, True]}, ensure_ascii=False)[:900])


@part(3)
def _():
    from skribl import delete_post, replace_post
    from skribl.views import count_play
    if not PG:
        check("two changes and a play at once: SQLite has one writer (the postgresql lane asks it)", True)
        return
    out = {}
    for name, third in (("a play", lambda sid: count_play(sid)), ("a delete", lambda sid: delete_post(sid, **MINE))):
        clear()
        sid, _key = loose()
        said, one, two, mid = {}, Stop("done"), Stop("found"), threading.Event()

        def found(conn, cur, statement, params, *_):
            """The third has waited for the row, found the drawing changed, and is about to ask for the newest version's."""
            at = getattr(HELD, "at", None)
            if at is two and "SELECT skribl_posts.id" in statement and "public_id" in statement and one.go.is_set():
                two.here()

        def run(k, what, at=None):
            HELD.at = at
            try:
                said[k] = host(what)
            except Exception as e:  # noqa: BLE001
                said[k] = type(getattr(e, "orig", None) or e).__name__
            finally:
                HELD.at = None
                at and at.there.set()

        def second():
            """The next change, to the version the first has made: it takes that one's row, and then wants the earlier one's."""
            newest = rows("select public_id from skribl_posts where replaced_by is null")[0][0]
            import skribl.creation as creation
            make = creation.create_post

            def slowly(*a, **k):
                mid.set()                                   # (the newest version's row is this one's)
                until(lambda: waiting() or "third" in said, 3)      # (and the third wants it, or has been and gone)
                return make(*a, **k)
            creation.create_post = slowly
            try:
                return replace_post(newest, {**drawing(lines=CHANGED), "title": "The second"}, **MINE)
            finally:
                creation.create_post = make
        sa.event.listen(ENGINE, "after_cursor_execute", found)
        try:
            a = threading.Thread(target=run, args=("first", lambda: replace_post(sid, {**drawing(lines=CHANGED), "title": "The first"}, **MINE), one))
            b = threading.Thread(target=run, args=("third", lambda: third(sid), two))
            a.start()
            one.there.wait(15)
            b.start()
            until(lambda: waiting())
            one.go.set()
            a.join(20)
            two.there.wait(5)
            c = threading.Thread(target=run, args=("second", second))
            c.start()
            mid.wait(5)
            two.go.set()
            b.join(20)
            c.join(20)
        finally:
            sa.event.remove(ENGINE, "after_cursor_execute", found)
        d, _p, _d = left()
        out[name] = [said, sorted(len([v for v in d.values() if not v["newer"]]) for _ in (0,)), [v["plays"] for v in d.values() if not v["newer"]]]
    clear()
    check("one change just in, the next being saved, and somebody pressing Play in between: all three are done, and the play is counted", out["a play"] == [{"first": True, "second": True, "third": True}, [1], [1]], json.dumps(out["a play"]))
    check("...and the same with a Delete in between: nobody is refused because each had the row the other wanted", all(v in (True, "gone") for v in out["a delete"][0].values()) and out["a delete"][1] in ([0], [1]), json.dumps(out["a delete"]))


    def as_before(sid):
        """A play written down as the version before this one does it, in the minute of a deploy: the row that names the drawing, and then the count on the drawing."""
        post = db.session.execute(sa.select(SkriblPost.id).where(SkriblPost.public_id == sid)).scalar()
        db.session.execute(sa.text("insert into skribl_views (post_id, viewer_hash, day, created_at) values (:p, 'an old one', '2027-01-01', now())"), {"p": post})
        time.sleep(.4)
        db.session.execute(sa.text("update skribl_posts set views_total = views_total + 1 where id = :p"), {"p": post})
    out = {}
    for name, call in (("a delete", lambda sid: delete_post(sid, **MINE)), ("a change", lambda sid: replace_post(sid, drawing(lines=CHANGED), **MINE))):
        clear()
        sid, _key = loose()
        got = [None, None]

        def go(i, what, sid=sid, got=got):
            time.sleep(i * .15)
            try:
                got[i] = host(lambda: what(sid))
            except Exception as e:  # noqa: BLE001
                got[i] = type(getattr(e, "orig", None) or e).__name__
        ts = [threading.Thread(target=go, args=(i, w)) for i, w in enumerate((as_before, call))]
        [x.start() for x in ts]
        [x.join(15) for x in ts]
        out[name] = got
    clear()
    check("in the minute of a deploy, a play being written down by the version before this one: a delete and a change are both done beside it", out == {"a delete": [True, True], "a change": [True, True]}, json.dumps(out))


@part(4)
def _():
    def shown(pid):
        with app.app_context():
            p = db.session.execute(sa.select(Post).where(Post.public_id == pid)).scalar_one()
            return p.words, p.edited_at is not None, p.skribl_id
    pid = Asks(juno).post("/posts", {"words": "As it was", "payload": drawing()})["post"]
    was = shown(pid)
    bad = drawing(lines=CHANGED)
    bad["frames"][0]["music"] = {"data": "data:audio/wav;base64,AAAA", "name": "x.wav"}
    no = Asks(juno).ask(f"/p/{pid}/edit", {"words": "Changed @kit", "payload": bad})
    named = rows("select count(*) from social_mentions where person_id = ?", kit[0])[0][0]
    check("a change whose song can't be read is refused, and the post is as it was: its words too, and nobody they name is told", no.status_code == 400 and "music" in str(no.get_json()) and shown(pid) == was and named == 0, json.dumps([no.status_code, no.get_json(), shown(pid), named]))
    yes = Asks(juno).ask(f"/p/{pid}/edit", {"words": "Changed @kit", "payload": drawing(lines=CHANGED)})
    named = rows("select count(*) from social_mentions where person_id = ?", kit[0])[0][0]
    now = shown(pid)
    with app.app_context():
        d = db.session.execute(sa.select(SkriblPost).where(SkriblPost.public_id == now[2])).scalar_one()
        kept = d.title, MARK in json.dumps(d.payload_json)
    check("...and the same with a song left out of it is saved: its words, its drawing named by them, and who they name", yes.status_code == 200 and now[0] == "Changed @kit" and now[1] and now[2] != was[2] and kept == ("Changed @kit", True) and named == 1, json.dumps([yes.status_code, now, kept, named]))
    words = Asks(juno).ask(f"/p/{pid}/edit", {"words": "Words alone"})
    check("a change of words alone leaves its drawing where it was", words.status_code == 200 and shown(pid)[0] == "Words alone" and shown(pid)[2] == now[2], json.dumps([words.status_code, shown(pid)]))

    from skribl import delete_post, replace_post, set_post_visibility
    from skribl.wrapping import set_post_wrap

    def two(**k):
        """A drawing from nobody's Library and the newest version of it, and its key: a page open since before the change has the first."""
        sid, key = loose(by=None)
        host(lambda: replace_post(sid, drawing(lines=CHANGED), delete_token=key, **k))
        return sid, rows("select replaced_by from skribl_posts where public_id = ?", sid)[0][0], key
    seen = lambda *ids: dict(rows(f"select public_id, visibility from skribl_posts where public_id in ({','.join('?' * len(ids))})", *ids))      # noqa: E731
    sid, new, key = two()
    late = host(lambda: set_post_wrap(sid, {"at": 25}, drawing()["thumbnail"], delete_token=key))
    on = host(lambda: set_post_wrap(new, {"at": 25}, drawing()["thumbnail"], delete_token=key))
    check("from a page that was open before the drawing was changed: a wrap is told so, and on the drawing as it is it is saved", "changed since" in str(late) and on is True, json.dumps([late, on]))
    hide = host(lambda: set_post_visibility(sid, "private", delete_token=key)), seen(new)
    take = host(lambda: delete_post(sid, delete_token=key)), seen(sid, new)
    check("...its link made private is the drawing's as it is now, and a delete is of all of it", hide == (True, {new: "private"}) and take == (True, {}), json.dumps([hide, take]))
    sid, new, key = two(keep_previous=True)
    only = host(lambda: set_post_visibility(sid, "private", delete_token=key)), seen(sid, new)
    gone = host(lambda: delete_post(sid, delete_token=key)), seen(sid, new)
    check("...but one that was kept whole, because something names it, is itself", only == (True, {sid: "private", new: "unlisted"}) and gone == (True, {new: "unlisted"}), json.dumps([only, gone]))


R.end(5)
