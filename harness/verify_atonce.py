"""TWO TABS, ONE POST: whichever is pressed first is done before the next one looks (Jan 1; the cold read of the songs' work, which
found the worst of it; DECISIONS.md, "Two tabs, one post").

A change to a posted drawing makes a new version and empties the one before it (skribl.replace_post). So whoever had read which drawing a
post has a moment earlier was holding what was about to be an old one. Saved in one tab and sent Back to the Studio in another, a change was
in neither the draft nor the post; a post taken back left the changed drawing up; one taken down by an admin left it up too.

   1. EVERY TWO OF THEM, EACH OF THE TWO FIRST: a change, Delete, Back to your Studio, Describe it, an admin's Take it down, a play and
      somebody drawing back (two hands), on one post of Juno's. One is stopped where it matters and the other let run as far as it can:
      stopped as soon as it has read the post (so the other overtakes it), and stopped with everything done and nothing committed (so the other
      meets it). Then what is left is read: no answer that was not true, nothing left up in no post, nobody refused for somebody else's sake.
      An older drawing posted as it is deleted; and a change, or a description, on its way from a slow phone, which holds nobody up.
   2. A HOST WITH NO ROW OF ITS OWN: a change beside another, a delete, Back to the Studio, a link made private, a wrap, a description, a play
      and a report.
   3. TWO CHANGES, ONE AFTER THE OTHER, as somebody presses Play: nobody waits for each other in a ring. And the minute of a deploy, with the version before this one counting plays.
   4. A CHANGE THAT IS REFUSED CHANGES NOTHING; a page that was open from before one is told so, and an operator means the drawing whichever
      version they name; a play is its own version's, once a day for one person, and counted last.
   5. TWO PEOPLE, OR TWO PLACES: a post and a draw-back on it both taken back; each small switch on a post, a comment, a drawn one and a
      quote as the post goes; an account, and what its person does in another tab; the Gallery's art made into posts as a drawing is deleted;
      a drawing with a key brought into an account as it is changed; and who waits for nobody while a change is being saved.

   6. THE ROOM CARD'S BUTTON (running.js: each song kept once, and then the room they left given back a few drawings at a time) beside each of the seven of
      part 1, each of the two first, on a post whose drawing has its song inside it from before. What is left is read as in 1; and the song is there, and none
      is that nobody has.

ON POSTGRESQL, where DATABASE_URL names one: SQLite has one writer, so 1 to 3, and 5 and 6, never happen there, and say so. Each is made to happen, not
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
    """Where a request stops: `reads`, as soon as it has read `of` (a table) for the first time; `holds`, as soon as it has a row of it in hand;
    `writes`, as soon as it has written to one; or `done`, as it is about to commit. `holds 2`: the second time it does."""
    def __init__(self, when, of="social_posts"):
        when, _, nth = when.partition(" ")
        self.still = int(nth or 1)
        self.when, self.of, self.look = when, of, re.compile(r"\bFROM " + of + r"\b" + (r"(.|\n)*\bFOR (NO KEY )?UPDATE" if when == "holds" else ""))
        self.there, self.go, self.hit = threading.Event(), threading.Event(), 0

    def here(self):
        self.still -= 1
        if self.still == 0:
            self.there.set()
            self.go.wait(15)


HELD = threading.local()


def _read(conn, cur, statement, *_):
    at = getattr(HELD, "at", None)
    if at and (at.when in ("reads", "holds") and statement.startswith("SELECT") and at.look.search(statement) or at.when == "writes" and statement.startswith("UPDATE " + at.of + " ")):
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
        PG or c.execute("pragma foreign_keys = on")      # (what hangs on a row goes with it, as it does on PostgreSQL: SQLite gives its number to the next one)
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


def takes_down(pid, kind="post"):
    a = Asks(owner)
    with app.test_request_context("/"):
        token = next(iter(a.h.values()))
    r = a.c.post("/reports/down", data={"kind": kind, "target": pid, "csrf": token, "csrf_token": token}, headers=a.h, base_url=BASE)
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
    elif drafts:
        bad.append("a draft nobody was told of")
    len(ok.get("studio", [])) + len(ok.get("delete", [])) > 1 and bad.append("gone twice")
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
    from skribl import SkriblChanged, SkriblNotFound, SkriblRefused
    n = next(ADDR)
    with app.test_request_context("/", base_url=BASE, environ_base={"REMOTE_ADDR": f"10.9.{n // 250 % 250}.{n % 250 + 1}"}):
        try:
            what()
            db.session.commit()
            return True
        except SkriblNotFound as e:
            db.session.rollback()
            return e.message if isinstance(e, SkriblChanged) else "gone"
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
    host(lambda: got.append(create_post({**drawing(), "visibility": who.get("seen", "unlisted")}, author_id=who.get("by", juno[1]))))
    return got[0].public_id, got[0].delete_token


MINE = {"author_id": juno[1]}


@part(1)
def _():
    if not PG:
        check("every two of them at once: SQLite has one writer, so there is no such moment (the postgresql lane asks it)", True)
        return
    wrong, met, t0 = {}, 0, time.time()
    goes = [(a, b, when, answered) for answered in (False, True) for a in DOES for b in DOES for when in ("reads", "done") if not answered or "save" in (a, b)]
    goes += [(a, b, "holds", False) for a in DOES for b in DOES if a != "play" and "take down" in (a, b)]      # (an admin's goes through Skribl's own row too: whoever has one of the two is never waiting for the other)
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
            wrong[f"{a}, then {b} ({ {'reads': 'overtaken', 'holds': 'in hand', 'done': 'met'}[when]}{', drawn back on' if answered else ''})"] = bad
    clear()
    of = lambda *names: {k: v for k, v in wrong.items() if any(n in k for n in names)}      # noqa: E731
    say = lambda w: json.dumps(w, ensure_ascii=False)[:900]      # noqa: E731
    check(f"every two of the seven, each first, each stopped at two moments, and the change beside each once more on a post somebody has drawn back on ({len(goes)} goes, both done in {met}): nobody is refused because of somebody else, and nobody is told anything untrue", (bool(OF) or (len(goes) == 136 and met > 65)) and not wrong, say(wrong))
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

    def slowly(pid, path, body, other):
        """`body` sent by Juno from a slow phone, and `other` pressed while most of it is still on its way: what that answered by then, and what each did in the end."""
        raw, said = json.dumps(body).encode(), {}
        phone = http.client.HTTPConnection("localhost", SRV.server_port, timeout=20)
        phone.request("POST", f"/p/{pid}/{path}", headers={"Content-Type": "application/json", "Content-Length": str(len(raw)), "Cookie": f"{security.COOKIE}={cookie(juno)}", **Asks(juno).h})
        phone.send(raw[:12])
        until(lambda: waiting(of="state = 'idle in transaction'"), 5)      # (it knows who is asking, and waits for the rest of it)
        t = threading.Thread(target=lambda: said.update(other=DOES_ALL[other](pid, None)))
        t.start()
        t.join(3)
        meanwhile = said.get("other", "waits")
        phone.send(raw[12:])
        said["slow"] = phone.getresponse().status
        t.join(10)
        return [meanwhile, said["slow"]]
    pid = Asks(juno).post("/posts", {"words": "A house", "payload": drawing()})["post"]
    got = {"a change": slowly(pid, "edit", {"words": "Changed", "payload": drawing(lines=CHANGED)}, "describe"), "Describe it": slowly(pid, "told", {"told": "A small house"}, "save")}
    clear()
    check("a change, or a description, that is still on its way from a slow phone holds nobody up", got == {"a change": [200, 200], "Describe it": [200, 200]}, json.dumps(got))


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

    from skribl import delete_post, describe_drawing, draft_from_post, replace_post, set_post_visibility
    from skribl.wrapping import set_post_wrap

    def two(by=None, **k):
        """A drawing of nobody's (or of Juno's) and the newest version of it, and its key: a page open since before the change has the first."""
        sid, key = loose(by=by)
        host(lambda: replace_post(sid, drawing(lines=CHANGED), author_id=by, delete_token=key, **k))
        return sid, rows("select replaced_by from skribl_posts where public_id = ?", sid)[0][0], key
    seen = lambda *ids: dict(rows(f"select public_id, visibility from skribl_posts where public_id in ({','.join('?' * len(ids))})", *ids))      # noqa: E731
    card = drawing()["thumbnail"]
    asked = {
        "a change": lambda sid, **who: replace_post(sid, drawing(), **who),
        "a wrap": lambda sid, **who: set_post_wrap(sid, {"at": 25}, card, **who),
        "its link made private": lambda sid, **who: set_post_visibility(sid, "private", **who),
        "a delete": lambda sid, **who: delete_post(sid, **who),
        "a description": lambda sid, **who: describe_drawing(sid, "A small house", **who),
        "back to the Studio": lambda sid, **who: draft_from_post(sid, **who),
    }
    late, strangers, kept, by_key = {}, {}, {}, {}
    for whole in (False, True):      # (the version before it emptied; and kept whole, because something names it)
        for by in (None, juno[1]):
            more = {"keep_previous": True} if whole else {}
            sid, new, key = two(by, **more)
            them = {"author_id": by} if by else {"delete_token": key}
            for name, call in asked.items():
                if by is None and name not in ("a change", "a wrap"):
                    continue      # (two are for somebody signed in; and the other two are of all of it, whichever version its key comes with: below)
                late[f"{name} ({'hers' if by else 'by its key'}{', kept whole' if whole else ''})"] = host(lambda: call(sid, **them))
                by and strangers.update({name: host(lambda: call(sid, author_id=kit[1]))})
            kept[f"{bool(by)}, {whole}"] = seen(sid, new) == {sid: "unlisted", new: "unlisted"} and [host(lambda: asked[n](new, **them)) for n in ("a wrap", "its link made private", "a delete")] == [True] * 3 and seen(sid, new) == {}
            if by is None:
                sid, new, key = two(None, **more)
                by_key[whole] = [host(lambda: asked["its link made private"](sid, **{"delete_token": key})), sorted(seen(sid, new).values()), host(lambda: asked["a delete"](sid, **{"delete_token": key})), seen(sid, new)] == [True, ["private"] * 2, True, {}]
    check(f"from a page that was open before the drawing was changed, whoever's it is ({len(late)} asked): each is told that it has changed, and nothing is done to it", len(late) == 16 and all("changed since" in str(v) for v in late.values()) and all(kept.values()) and len(kept) == 4, json.dumps([{k: v for k, v in late.items() if "changed since" not in str(v)}, kept]))
    check("...but whoever has its key, and the id from before, can still hide all of it and take all of it back", by_key == {False: True, True: True}, json.dumps(by_key))
    from skribl import moving
    old = {}
    for signed in (False, True):
        for name in ("a change", "a wrap", "its link made private", "a delete"):
            sid, new, key = two()
            with app.test_request_context("/", base_url=BASE):
                moving.claim(moving.pack([{"id": new, "tok": key}], [])["token"], juno[1])
                db.session.commit()
            said = host(lambda: asked[name](sid, delete_token=key, author_id=juno[1] if signed else None))
            if said is True or seen(new) != {new: "unlisted"}:
                old[f"{name} ({'signed in' if signed else 'signed out'})"] = [said, seen(new)]
    check("the key of a drawing that has since been brought into an account does nothing any more, on its first id either, whoever is asking", not old, json.dumps(old))
    check("...and somebody it is not is told nothing of that: it is as gone as one that never was", strangers == {n: "gone" for n in asked}, json.dumps(strangers))

    out = {}
    for whole in (False, True):
        sid, new, key = two(juno[1], **({"keep_previous": True} if whole else {}))
        hidden = host(lambda: set_post_visibility(sid, "withheld", require_author=False)), set(seen(sid, new).values()), plays(sid), plays(new)
        gone = host(lambda: delete_post(sid, require_author=False)), seen(sid, new)
        out[whole] = [hidden == (True, {"withheld"}, 404, 404), gone == (True, {}), str(hidden), str(gone)]
    check("an operator means the drawing, whichever version is named: all of it is withheld, and all of it is deleted", all(v[:2] == [True, True] for v in out.values()), json.dumps(out))

    clear()
    rows_gone("skribl_reports")
    pid = Asks(juno).post("/posts", {"words": "A house", "payload": drawing()})["post"]
    its = lambda: rows("select skribl_id from social_posts where public_id = ?", pid)[0][0]      # noqa: E731
    was_ = its()
    DOES_ALL["draw back"](pid, was_)
    DOES_ALL["save"](pid, was_)
    r = app.test_client()
    token = re.search(r"skribl_csrf=([^;]+)", " ".join(r.get("/skribl-pad", base_url=BASE).headers.getlist("Set-Cookie"))).group(1)
    told = r.post(f"/api/skribls/{was_}/report", json={"reason": "spam"}, headers={"X-Skribl-CSRF": token}, base_url=BASE).status_code
    queue = Asks(owner).page("/reports")
    on = [w for w, x in (("the post", pid), ("the drawing as it was", was_), ("the drawing as it is", its())) if f'value="{x}"' in queue]
    down = takes_down(pid)
    up = [plays(was_), plays(its())]
    check("a drawing somebody has drawn back on, changed, and reported from a page that was open before: what the admin is asked about is the post, and taken down, no version of it plays", told == 202 and on == ["the post"] and down == 200 and up == [404, 404], json.dumps([told, on, down, up]))

    clear()
    pid = Asks(juno).post("/posts", {"words": "A house", "payload": drawing()})["post"]
    was_ = its()
    DOES_ALL["draw back"](pid, was_)
    DOES_ALL["save"](pid, was_)
    got = plays(was_), {k: [v["plays"], v["counted"]] for k, v in left()[0].items() if k in (was_, its())}
    check("somebody plays the drawing that a draw-back answers, which was kept for it: it plays, and the play is that one's", got == (200, {was_: [1, 1], its(): [0, 0]}), json.dumps(got))
    one = lambda sid: app.test_client().get(f"/api/skribls/{sid}", base_url=BASE, environ_base={"REMOTE_ADDR": "10.7.7.7"}).status_code      # noqa: E731
    sid, _key = loose()
    first = one(sid)
    new = host(lambda: replace_post(sid, drawing(lines=CHANGED), **MINE)) and rows("select replaced_by from skribl_posts where public_id = ?", sid)[0][0]
    again = one(new), one(new)
    now = left()[0][new]
    check("one person who watches it, and again once it has been changed, is one play that day", (first, again, now["plays"], now["counted"]) == (200, (200, 200), 1, 1), json.dumps([first, again, now["plays"], now["counted"]]))

    out = {}
    for whole in (False, True):
        sid, new, key = two(**({"keep_previous": True} if whole else {}))
        for why in ("wrap", "edit", "watch"):
            r_ = app.test_client().get(f"/api/skribls/{sid}?for={why}", base_url=BASE, headers={"X-Skribl-Delete-Token": key}, follow_redirects=True)
            out[f"{why}{', kept whole' if whole else ''}"] = {sid: "as it was", new: "as it is"}.get((r_.get_json() or {}).get("id")), (r_.get_json() or {}).get("changeHere")
    check("opened by an earlier address to be wrapped again or changed, it is the drawing as it is now, and can be changed; to be watched, one kept whole is itself",
          out == {"wrap": ("as it is", None), "edit": ("as it is", True), "watch": ("as it is", None), "wrap, kept whole": ("as it is", None), "edit, kept whole": ("as it is", True), "watch, kept whole": ("as it was", None)}, json.dumps(out))

    asks = []

    def noting(conn, cur, statement, *_):
        getattr(HELD, "noted", None) is not None and asks.append(statement)
    sid, _key = loose()      # (somebody's: whose it is is the last thing an answer reads)
    sa.event.listen(ENGINE, "after_cursor_execute", noting)
    try:
        HELD.noted = True
        plays(sid)
    finally:
        HELD.noted = None
        sa.event.remove(ENGINE, "after_cursor_execute", noting)
    at = [i for i, q in enumerate(asks) if q.startswith("UPDATE skribl_posts") and "views_total" in q]
    after = [q for q in asks[at[0] + 1:] if "RELEASE" not in q and "SAVEPOINT" not in q and "skribl_views" not in q] if at else None
    check("a play is counted once everything it hands over has been read, so whoever wants the drawing next waits for the count alone", len(at) == 1 and after == [], json.dumps([len(at), [q[:90] for q in (after or asks)]]))


@part(5)
def _():
    if not PG:
        check("two people, or two places, at once: SQLite has one writer, so there is no such moment (the postgresql lane asks it)", True)
        return
    from skribl import moving, replace_post
    from social.accounts import delete_person
    from social.art import adopt
    say = lambda w: json.dumps(w, ensure_ascii=False)[:900]      # noqa: E731
    zoe = person("zoe", "Zoe Lind")
    ROSE = drawing(lines=[line(RED, (.2, .2), (.8, .2))])
    press = lambda who, path, body: Asks(who).ask(path, body).status_code      # noqa: E731
    posted = lambda who, body: Asks(who).post("/posts", body)["post"]      # noqa: E731
    sid_of = lambda pid: rows("select skribl_id from social_posts where public_id = ?", pid)[0][0]      # noqa: E731

    def strays():
        """The drawings that are up and in no place: no post, no comment, and none that a draw-back was drawn on."""
        held = {r[0] for r in rows("select skribl_id from social_posts union select drawn_on_skribl_id from social_posts union select skribl_id from social_comments")}
        return [r[0] for r in rows("select public_id from skribl_posts where replaced_by is null") if r[0] not in held]

    def pairs(name, make, a, b, right, whens=("reads", "holds", "done"), of="social_posts"):
        """`a` and `b` on what `make` makes, each of the two first, each stopped at every one of `whens`: what `right(said, made)` says is wrong."""
        bad, met = {}, 0
        for first in (True, False):
            for when in whens:
                clear()
                made = make()
                said = race(lambda: a(made), lambda: b(made), when, of) if first else race(lambda: b(made), lambda: a(made), when, of)[::-1]
                wrong = right(said, made)
                met += said == [200, 200]
                if wrong:
                    bad[f"{name} ({'first' if first else 'second'}, {when})"] = [said, wrong]
        return bad, met

    # Two people's own, on two posts that hang together.
    def hung():
        pid = posted(juno, {"words": "A house", "payload": drawing()})
        return pid, posted(kit, {"words": "", "draw_back": pid, "payload": ROSE})
    def quoted():
        pid = posted(juno, {"words": "A house", "payload": drawing()})
        return pid, posted(zoe, {"words": "Look", "quote": pid, "payload": ROSE})
    bad, met, t0 = {}, 0, time.time()
    for does in ("delete", "studio"):
        for name, make, who in (("draw-back", hung, kit), ("quote", quoted, zoe)):
            for other, press_ in (("deleted", lambda m, who=who: press(who, f"/p/{m[1]}/delete", {})), ("its words changed", lambda m, who=who: press(who, f"/p/{m[1]}/edit", {"words": "Again"}))):
                b_, m = pairs(f"Juno's {does}, the {name} {other}", make, lambda m: press(juno, f"/p/{m[0]}/{does}", {}), press_,
                              lambda said, m: said != [200, 200] and "refused" or strays() and "a drawing left" or len(rows("select 1 from social_posts")) != (other != "deleted") and "a post left, or one too few")
                bad.update(b_)
                met += m
    def both_hers():
        pid = posted(juno, {"words": "A house", "payload": drawing()})
        return pid, posted(juno, {"words": "Look", "quote": pid, "payload": ROSE})
    b_, m = pairs("her own quote of it, both back to the Studio", both_hers, lambda m: press(juno, f"/p/{m[0]}/studio", {}), lambda m: press(juno, f"/p/{m[1]}/studio", {}),
                  lambda said, m: said != [200, 200] and "refused" or strays() and "a drawing left" or rows("select 1 from social_posts") and "a post left" or len(left()[2]) != 2 and "not two drafts", whens=("reads", "holds", "writes", "done"))
    bad.update(b_)
    met += m
    check("somebody deletes their post, or sends it back to their Studio, as somebody else deletes or changes what hangs on it, a draw-back or a quote; or as their own quote of it goes back too: both are done, whoever was first", not bad and met == 56, say([met, bad]))

    # The small switches, as the post they are on goes.
    alone = lambda: (posted(juno, {"words": "A house", "payload": drawing()}),)      # noqa: E731
    small = {
        "who can draw back": (alone, lambda m: press(juno, f"/p/{m[0]}/drawback-by", {"by": "nobody"}), lambda m: press(juno, f"/p/{m[0]}/delete", {})),
        "who can quote": (alone, lambda m: press(juno, f"/p/{m[0]}/quote-by", {"by": "nobody"}), lambda m: press(juno, f"/p/{m[0]}/delete", {})),
        "who can comment": (alone, lambda m: press(juno, f"/p/{m[0]}/comment-by", {"by": "nobody"}), lambda m: press(juno, f"/p/{m[0]}/studio", {})),
        "the eye": (alone, lambda m: press(juno, f"/p/{m[0]}/gallery", {"gallery": False}), lambda m: press(juno, f"/p/{m[0]}/studio", {})),
        "take my drawing out": (quoted, lambda m: press(juno, f"/p/{m[1]}/detach", {"out": True}), lambda m: press(zoe, f"/p/{m[1]}/delete", {})),
        "hide their draw-back": (hung, lambda m: press(juno, f"/p/{m[1]}/shown", {"shown": False}), lambda m: press(kit, f"/p/{m[1]}/delete", {})),
    }
    bad, both = {}, {}
    for name, (make, switch, goes) in small.items():
        b_, both[name] = pairs(name, make, switch, goes, lambda said, m: (said[1] != 200 and "the post is there") or (said[0] not in (200, 404) and "not a true answer"))
        bad.update(b_)
    check("each of the six small switches on a post, as the post goes: it is done, or told that the post has gone", not bad and all(both.values()), say([bad, both]))

    # Put on it, as it goes.
    def taken(said, m):
        return said[1] != 200 and "the post is there" or said[0] not in (200, 404) and "not a true answer" or strays() and f"left up in no place: {len(strays())}"
    bad, both = {}, {}
    for name, body, path in (("a drawn comment", {"words": "Oh!", "payload": ROSE}, "comments"), ("a comment", {"words": "Oh!"}, "comments")):
        for does in ("delete", "studio"):
            b_, both[f"{name}, {does}"] = pairs(f"{name}, as it goes by {does}", alone, lambda m: press(zoe, f"/p/{m[0]}/{path}", body), lambda m: press(juno, f"/p/{m[0]}/{does}", {}), taken)
            bad.update(b_)
    b_, both["a quote"] = pairs("a quote", alone, lambda m: press(zoe, "/posts", {"words": "Look", "quote": m[0], "payload": ROSE}), lambda m: press(juno, f"/p/{m[0]}/delete", {}), taken)
    bad.update(b_)
    check("a comment, a drawn one and a quote, as the post they are on goes: each is there or told that it has gone, and no drawing is left up in no place", not bad and all(both.values()), say([bad, both]))

    # An answer, as what it answers is taken back.
    def talk():
        pid = posted(juno, {"words": "A house", "payload": drawing()})
        press(kit, f"/p/{pid}/comments", {"words": "Hm."})
        return pid, rows("select public_id from social_comments")[0][0]
    there = lambda: rows("select count(*) from social_comments where person_id = ? and skribl_id is not null", zoe[0])[0][0]      # noqa: E731
    bad, met = pairs("an answer", talk, lambda m: press(zoe, f"/p/{m[0]}/comments", {"words": "Oh!", "payload": ROSE, "answer_to": m[1]}), lambda m: press(kit, f"/c/{m[1]}/delete", {}),
                     lambda said, m: said[1] != 200 and "the comment is there" or said[0] not in (200, 404) and "not a true answer" or there() != (said[0] == 200) and "told it is up, and it is not" or strays() and "left up in no place",
                     of="social_comments")
    check("somebody answers a comment with a drawing as it is taken back: their answer is there, where that was, or they are told that it has gone", not bad and met >= 2, say([met, bad]))

    # Somebody's account, and what they do in another tab.
    def leaves(who):
        with app.test_request_context("/", base_url=BASE, environ_base={"REMOTE_ADDR": "10.6.6.6"}):
            try:
                delete_person(db.session, who[0])
                db.session.commit()
                return 200
            except Exception as e:  # noqa: BLE001 -- said in its row
                db.session.rollback()
                return type(getattr(e, "orig", None) or e).__name__
    n = iter(range(1000))

    # A comment with everything on it, as it is taken back and its post goes; and two at once in one conversation.
    def carried():
        k = next(n)
        w = person(f"goes{k}", f"Goes {k}")
        pid = posted(w, {"words": "A house", "payload": drawing()})
        press(kit, f"/p/{pid}/comments", {"words": "Hm @juno", "payload": ROSE})
        c = rows("select public_id from social_comments")[0][0]
        for path, body in (("like", {"liked": True}), ("bookmark", {"bookmarked": True}), ("repost", {"reposted": True})):
            assert press(zoe, f"/c/{c}/{path}", body) == 200, path
        posted(zoe, {"words": "Look", "quote_comment": c})
        return w, pid, c
    nothing = lambda: strays() and "a drawing left up" or rows("select 1 from social_comments") and "a comment left" or rows("select 1 from social_likes union all select 1 from social_mentions") and "something of it left"      # noqa: E731
    bad, met = {}, 0
    for name, goes in (("by Delete", lambda m: press(m[0], f"/p/{m[1]}/delete", {})), ("to the Studio", lambda m: press(m[0], f"/p/{m[1]}/studio", {})), ("with its maker's account", lambda m: leaves(m[0]))):
        for by, back in (("its author", lambda m: press(kit, f"/c/{m[2]}/delete", {})), ("the post's maker", lambda m: press(m[0], f"/c/{m[2]}/delete", {})), ("nobody, and it is hidden", lambda m: press(m[0], f"/c/{m[2]}/hide", {"hidden": True})),
                         ("nobody, and an admin takes it down", lambda m: takes_down(m[2], "comment"))):
            b_, m = pairs(f"taken back by {by}, as the post goes {name}", carried, back, goes, lambda said, m: said[1] != 200 and "refused" or said[0] not in (200, 404) and "not a true answer" or nothing(), whens=("holds", "done"), of="social_comments")
            bad.update(b_)
            met += m
    check("a comment with a heart, a drawing, a name, a bookmark, a repost and a quote on it is taken back, by its author or from the post, or hidden, or taken down, as its post goes, or its maker's account: nobody is refused, and nothing of it is left", not bad and met >= 24, say([met, bad]))

    def under(*said):
        """A comment of Kit's that he has taken back, its place there for the answers of Zoe's under it."""
        pid = posted(juno, {"words": "A house", "payload": drawing()})
        press(kit, f"/p/{pid}/comments", {"words": "Hm."})
        top = rows("select public_id from social_comments")[0][0]
        for w_ in said:
            press(zoe, f"/p/{pid}/comments", {"words": w_, "answer_to": top})
        press(kit, f"/c/{top}/delete", {})
        return pid, *[rows("select public_id from social_comments where words = ?", w_)[0][0] for w_ in said]
    both_back = lambda said, m: said != [200, 200] and "refused" or rows("select 1 from social_comments") and "a place with nothing under it"      # noqa: E731
    bad, met = pairs("the two under a place", lambda: under("One", "Two"), lambda m: press(zoe, f"/c/{m[1]}/delete", {}), lambda m: press(juno, f"/c/{m[2]}/delete", {}), both_back, of="social_comments")
    b_, m = pairs("one of the two under a place, and the post", lambda: under("One", "Two"), lambda m: press(zoe, f"/c/{m[2]}/delete", {}), lambda m: press(juno, f"/p/{m[0]}/delete", {}),
                  lambda said, m: said[1] != 200 and "refused" or said[0] not in (200, 404) and "not a true answer" or nothing(), of="social_comments")
    bad.update(b_)
    check("the last two answers under a place are taken back at once, and one as the post goes: both, and the place with them", not bad and met + m >= 9, say([met + m, bad]))
    def with_an_answer():
        pid = posted(juno, {"words": "A house", "payload": drawing()})
        press(kit, f"/p/{pid}/comments", {"words": "Hm."})
        c = rows("select public_id from social_comments")[0][0]
        press(zoe, f"/p/{pid}/comments", {"words": "One", "answer_to": c})
        return pid, c
    clear()
    m = with_an_answer()
    said = race(lambda: press(zoe, f"/c/{m[1]}/like", {"liked": True}), lambda: press(kit, f"/c/{m[1]}/delete", {}), "done")
    hearts = len(rows("select 1 from social_likes"))
    check("a comment is taken back as somebody's heart for it is being written, an answer under it: the heart goes with it, and its place has none", said == [200, 200] and hearts == 0, say([said, hearts]))
    ROSY = {"words": "And", "payload": ROSE}
    bad, met = pairs("the last under a place, and an answer to it", lambda: under("One"), lambda m: press(juno, f"/p/{m[0]}/comments", {**ROSY, "answer_to": m[1]}), lambda m: press(zoe, f"/c/{m[1]}/delete", {}),
                     lambda said, m: said[1] != 200 and "refused" or said[0] not in (200, 404) and "not a true answer" or len(rows("select 1 from social_comments where words = 'And'")) != (said[0] == 200) and "told it is up, and it is not"
                     or said[0] == 404 and rows("select 1 from social_comments") and "a place with nothing under it" or strays() and "left up in no place", whens=("reads", "holds", "holds 2", "done"), of="social_comments")
    check("the last answer under a place is taken back as somebody answers it: theirs is there, or they are told that it has gone", not bad and met >= 2, say([met, bad]))

    def somebody(posts=True):
        k = next(n)
        w = person(f"goes{k}", f"Goes {k}")
        return w, loose(by=w[1])[0], posts and posted(w, {"words": "Mine", "payload": drawing()}), posts and posted(juno, {"words": "A house", "payload": drawing()})
    left_of = lambda said, m: (said[1] != 200 and "the account is there") or (rows("select 1 from social_people where id = ?", m[0][0]) and "the account is there") or (rows("select 1 from skribl_posts where user_id = ?", m[0][1]) and "a drawing of theirs is up")      # noqa: E731
    bad, both = {}, {}
    for name, act, refused in (
            ("a drawing in no post is deleted", lambda m: press(m[0], f"/b/{m[1]}/delete", {}), (200, 404)),
            ("a post is deleted", lambda m: press(m[0], f"/p/{m[2]}/delete", {}), (200, 404)),
            ("a change is saved", lambda m: press(m[0], f"/p/{m[2]}/edit", {"words": "W", "payload": drawing(lines=CHANGED)}), (200, 404)),
            ("a new post", lambda m: press(m[0], "/posts", {"words": "New", "payload": drawing()}), (200, 404, 503)),
            ("a drawn comment of theirs", lambda m: press(m[0], f"/p/{m[3]}/comments", {"words": "Oh!", "payload": ROSE}), (200, 404, 503))):
        b_, both[name] = pairs(name, somebody, act, lambda m: leaves(m[0]), lambda said, m: left_of(said, m) or (said[0] not in refused and "not an answer"), whens=("reads", "done"))
        bad.update(b_)
    def talked_on():
        """A drawing of theirs in no post, with a drawn comment of Zoe's on it, a quote of it and one of what she said."""
        k = next(n)
        w = person(f"goes{k}", f"Goes {k}")
        sid, _key = loose(by=w[1], seen="public")
        assert press(zoe, f"/b/{sid}/comments", {"words": "Oh!", "payload": ROSE}) == 200
        posted(zoe, {"words": "Look", "quote_drawing": sid})
        posted(kit, {"words": "Hm", "quote_comment": rows("select public_id from social_comments")[0][0]})
        return w, sid
    b_, both["one in no post, talked on and quoted"] = pairs("one in no post, talked on and quoted", talked_on, lambda m: press(m[0], f"/b/{m[1]}/delete", {}), lambda m: leaves(m[0]),
                                                             lambda said, m: left_of(said, m) or said[0] not in (200, 404) and "refused" or strays() and "left up in no place")
    bad.update(b_)
    b_, both["a change to one in no post"] = pairs("a change to one in no post", lambda: somebody(posts=False), lambda m: 200 if host(lambda: replace_post(m[1], drawing(lines=CHANGED), author_id=m[0][1])) is True else 404,
                                                   lambda m: leaves(m[0]), left_of, whens=("reads", "done"), of="skribl_posts")      # (the account's has read which drawings are theirs, and one of them is changed)
    bad.update(b_)

    def chain():
        """Zoe quotes a post of theirs, and they quote Zoe's: three that hang together, the first of them written again since (so the database comes to it last)."""
        k = next(n)
        w = person(f"goes{k}", f"Goes {k}")
        a = posted(w, {"words": "One", "payload": drawing()})
        b = posted(zoe, {"words": "Two", "quote": a})
        posted(w, {"words": "Three", "quote": b})
        press(w, f"/p/{a}/edit", {"words": "One, again"})
        return w, b
    def hers_once(stays):
        """Kit has drawn back on something of theirs (which is there still, or has gone), and they have hearted it and talked on it."""
        k = next(n)
        w = person(f"goes{k}", f"Goes {k}")
        a = posted(w, {"words": "One", "payload": drawing()})
        b = posted(kit, {"words": "", "draw_back": a, "payload": ROSE})
        press(w, f"/p/{b}/like", {"liked": True}), press(w, f"/p/{b}/comments", {"words": "Oh!"})
        stays or press(w, f"/p/{a}/delete", {})
        return w, b
    for stays in (True, False):
        b_, both[f"a draw-back on theirs ({stays})"] = pairs(f"a draw-back on something of theirs, {'there still' if stays else 'gone'}", lambda: hers_once(stays), lambda m: press(kit, f"/p/{m[1]}/delete", {}), lambda m: leaves(m[0]),
                                                            lambda said, m: left_of(said, m) or (said[0] != 200 and "refused"))
        bad.update(b_)
    def twice_on(quoting):
        """Somebody quotes a post of Juno's, or what was said on it, and then draws back on it: the older of their two is not the one a post lets go of first."""
        k = next(n)
        w = person(f"goes{k}", f"Goes {k}")
        pid = posted(juno, {"words": "A house", "payload": drawing()})
        press(kit, f"/p/{pid}/comments", {"words": "Hm."})
        posted(w, {"words": "Look", **({"quote": pid} if quoting == "it" else {"quote_comment": rows("select public_id from social_comments")[0][0]})})
        posted(w, {"words": "", "draw_back": pid, "payload": ROSE})
        return w, pid
    def answered():
        """Something they said, answered by Zoe, and taken back since; they had hearted her answer."""
        k = next(n)
        w = person(f"goes{k}", f"Goes {k}")
        pid = posted(juno, {"words": "A house", "payload": drawing()})
        press(w, f"/p/{pid}/comments", {"words": "Hm."})
        top = rows("select public_id from social_comments")[0][0]
        press(zoe, f"/p/{pid}/comments", {"words": "One", "payload": ROSE, "answer_to": top})
        c = rows("select public_id from social_comments where words = 'One'")[0][0]
        press(w, f"/c/{c}/like", {"liked": True}), press(w, f"/c/{top}/delete", {})
        return w, c
    b_, both["an answer to what they had said"] = pairs("an answer to what they had said", answered, lambda m: press(zoe, f"/c/{m[1]}/delete", {}), lambda m: leaves(m[0]),
                                                        lambda said, m: left_of(said, m) or said[0] != 200 and "refused" or strays() and "left up in no place", of="social_comments")
    bad.update(b_)
    for quoting in ("it", "what was said on it"):
        b_, both[f"a post they quoted ({quoting}) and drew back on"] = pairs(f"a post they quoted ({quoting}) and drew back on", lambda: twice_on(quoting), lambda m: press(juno, f"/p/{m[1]}/delete", {}), lambda m: leaves(m[0]),
                                                                       lambda said, m: left_of(said, m) or (said[0] != 200 and "refused"), whens=("holds", "writes"))
        bad.update(b_)
    b_, both["a post between two of theirs"] = pairs("a post between two of theirs", chain, lambda m: press(zoe, f"/p/{m[1]}/delete", {}), lambda m: leaves(m[0]), lambda said, m: left_of(said, m) or (said[0] != 200 and "refused"))
    bad.update(b_)
    check("somebody deletes their account as, in another tab, they delete a drawing, or a post, save a change, post, or draw a comment: the account goes, and nothing of theirs is left up", not bad and all(both.values()), say([bad, both]))

    # The Gallery's art made into posts as the server starts, and a drawing deleted that moment.
    def fills(m):
        with app.test_request_context("/", base_url=BASE):
            from social.models import Person
            made = adopt(db.session, m[0], db.session.get(Person, juno[0]), title="x")
            db.session.commit()
            return 200 if made is not None else 404
    bad, met = pairs("the fill", loose, fills, lambda m: press(juno, f"/b/{m[0]}/delete", {}), lambda said, m: sorted(said) != [200, 404] and "both, or neither" or len(left()[0]) != len(left()[1]) and "a post with no drawing, or a drawing in no post", whens=("reads", "done"))
    check("a drawing made into a post as a server starts, in the moment its maker deletes it: one of the two", not bad and met == 0, say(bad))

    # A drawing with a key, brought into an account as it is changed.
    out = {}
    for first in ("the change", "the claim"):
        for when in ("reads", "done"):
            clear()
            sid, key = loose(by=None)
            with app.test_request_context("/", base_url=BASE):
                token = moving.pack([{"id": sid, "tok": key}], [])["token"]
                db.session.commit()
            claims = lambda: host(lambda: moving.claim(token, juno[1]))      # noqa: E731
            change = lambda: host(lambda: replace_post(sid, drawing(lines=CHANGED), delete_token=key))      # noqa: E731
            said = race(change, claims, when, "skribl_posts") if first == "the change" else race(claims, change, when, "skribl_posts")[::-1]
            d = rows("select user_id, cast(payload_json as text) from skribl_posts where replaced_by is null")
            overtaken = (first == "the change") == (when == "reads")      # (the claim was in before the change was made)
            right = said == ["gone" if overtaken else True, True] and len(d) == 1 and d[0][0] == juno[1] and (MARK in d[0][1]) == (not overtaken)
            out[f"{first} first ({when})"] = [right, said, [x[0] for x in d]]
    check("a drawing with no account, changed with its key as it is brought into one: it is in the account, as it was last saved, and its key does nothing any more", all(v[0] for v in out.values()), say(out))

    # Nobody else waits for a change that is being saved.
    def beside(first, second):
        """How `second` went while `first` was done and not committed: its answer then, or 'waits'."""
        stop, got = Stop("done"), {}

        def run():
            HELD.at = stop
            try:
                got["first"] = first()
            finally:
                HELD.at = None
                stop.there.set()
        a, b = threading.Thread(target=run), threading.Thread(target=lambda: got.update(second=second()))
        a.start()
        stop.there.wait(10)
        b.start()
        b.join(3)
        then = got.get("second", "waits")
        stop.go.set()
        a.join(20)
        b.join(20)
        return then, got.get("first")
    out = {}
    for name, act in {"a heart": lambda p: press(zoe, f"/p/{p}/like", {"liked": True}), "a comment": lambda p: press(zoe, f"/p/{p}/comments", {"words": "Oh!"}),
                      "a drawn comment": lambda p: press(zoe, f"/p/{p}/comments", {"words": "Oh!", "payload": ROSE}), "a quote": lambda p: press(zoe, "/posts", {"words": "Look", "quote": p}),
                      "a repost": lambda p: press(zoe, f"/p/{p}/repost", {"reposted": True}), "a bookmark": lambda p: press(zoe, f"/p/{p}/bookmark", {"bookmarked": True}),
                      "its page": lambda p: app.test_client().get(f"/p/{p}", base_url=BASE).status_code}.items():
        clear()
        pid = alone()[0]
        out[name] = beside(lambda: DOES_ALL["save"](pid, None), lambda: act(pid))
    check("while a change is being saved, a heart, a comment, a drawn one, a quote, a repost, a bookmark and its page wait for nobody", out == {k: (200, 200) for k in out} and len(out) == 7, say(out))
    clear()
    pid = alone()[0]
    back = lambda who: press(who, "/posts", {"words": "", "draw_back": pid, "payload": ROSE})      # noqa: E731
    two = beside(lambda: back(kit), lambda: back(zoe))
    check("two people draw back on one post at once, and neither waits for the other", two == (200, 200), say(two))
    clear()
    print(f"      ({time.time() - t0:.0f}s)")


@part(6)
def _():
    if not PG:
        check("the Room card's button beside each of them: SQLite has one writer (the postgresql lane asks it)", True)
        return
    import base64
    import random
    import skribl.storage as storage
    storage.LOG = storage.PLAYED = float("inf")      # (how much log the server has standing is every suite's doing on it, and the button would rest for it: verify_songsonce 18)
    store, raw = app.blueprints["skribl"].skribl_media_store, random.Random("a song").randbytes(40_000)
    song = "data:audio/wav;base64," + base64.b64encode(b"RIFF" + (40_036).to_bytes(4, "little") + b"WAVEfmt " + bytes([16, 0, 0, 0, 1, 0, 1, 0, 34, 86, 0, 0, 34, 86, 0, 0, 1, 0, 8, 0]) + b"data" + (40_000).to_bytes(4, "little") + raw).decode()

    def from_before():
        """A post of Juno's, its drawing as one was kept before each song was kept once."""
        kinds, store._kinds = store._kinds, ()
        try:
            p = drawing()
            p["frames"][0]["music"] = {"data": song, "name": "a song.wav", "trimStart": 0, "trimEnd": 1}
            return Asks(juno).post("/posts", {"words": "A house", "payload": p})["post"]
        finally:
            store._kinds = kinds
    BUTTON = {"keep once": lambda pid, sid: Asks(owner).ask("/running/songs", {"after": 0}).status_code,
              "give back": lambda pid, sid: Asks(owner).ask("/running/songs", {"tidy": True, "before": 2 ** 31 - 1}).status_code}
    does, wrong, n, t0 = {**DOES, **BUTTON}, {}, 0, time.time()
    for b in BUTTON:
        for a in DOES:
            for first, when in [(b, w) for w in ("reads", "holds", "done")] + [(a, w) for w in ("reads", "done")]:
                clear()
                with OWN.connect() as c:
                    c.execute("delete from skribl_songs")
                pid = from_before()
                sid = rows("select skribl_id from social_posts where public_id = ?", pid)[0][0]
                second = a if first == b else b
                said = race(lambda: does[first](pid, sid), lambda: does[second](pid, sid), when, "skribl_posts" if first in ("play", b) else "social_posts")
                bad = [x for x in untrue((first, second), said) if x]
                hers = rows("select skribl_id from social_posts where public_id = ?", pid)
                if hers and a != "save":
                    got = (Asks(juno).c.get(f"/api/skribls/{hers[0][0]}", base_url=BASE).get_json(silent=True) or {}).get("skribl") or {"frames": [{}]}
                    (got["frames"][0].get("music") or {}).get("data") == song or bad.append("ITS SONG IS GONE")
                nobodys = rows("select count(*) from skribl_songs s where not exists (select 1 from skribl_post_media m where m.media_key = s.key)")[0][0]
                nobodys and bad.append(f"{nobodys} song(s) nobody has")
                n += 1
                if bad:
                    wrong[f"{first}, then {second} ({when})"] = bad
    clear()
    check(f"the Room card's button, moving older songs and then giving their room back, beside each of the seven ({n} goes): nobody is refused because of it, nothing untrue is said, the song is there, and none is left that nobody has",
          n == 10 * len(DOES) and not wrong, json.dumps(wrong, ensure_ascii=False)[:1200])
    print(f"      ({time.time() - t0:.0f}s)")


R.end(7)
