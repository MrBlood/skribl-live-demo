"""One of two stopped after EACH of its statements in turn, and the other let run until it ends or waits for a row; then the first goes on. First: a play that moves an older drawing's song, or the button; second: everything else anybody
can do to that drawing. And the other way round. What each was answered, what stands, what is left. TREE, FIRST=play,button SECOND=..., WAY=ab,ba, EVERY=n (each nth statement)."""
import os, sys
TREE = os.environ.get("TREE", "/tmp/claude-0/s/828744287579/scratchpad/cold/change"); sys.dont_write_bytecode = True; sys.path[:0] = [TREE, TREE + "/harness"]; os.environ["SKRIBL_STAND_IN"] = "0"; os.environ["SKRIBL_SONGS_ONCE"] = "1"; os.environ["SKRIBL_SOCIAL_TWO_HANDS"] = os.environ.get("TWO_HANDS", "0")
import base64, collections, hashlib, json, random, struct, threading, time
from namesite import app, Asks, BASE, db, drawing, juno, line, OWN, owner, person, sa, VIOLET
import logging; logging.disable(logging.CRITICAL)
STORE = app.blueprints["skribl"].skribl_media_store; assert OWN.url.startswith("postgres"); ana = person("ana", "Ana"); ben = person("ben", "Ben"); HELD = threading.local(); N = iter(range(10 ** 6))
def wav(seed, n=40_000): pcm = random.Random(seed).randbytes(n); return b"RIFF" + struct.pack("<I", 36 + n) + b"WAVEfmt " + struct.pack("<IHHIIHH", 16, 1, 1, 22050, 22050, 1, 8) + b"data" + struct.pack("<I", n) + pcm
url = lambda r: "data:audio/wav;base64," + base64.b64encode(r).decode()
class Stop:
    def __init__(self, nth): self.nth, self.n, self.there, self.go, self.at = nth, 0, threading.Event(), threading.Event(), None
def _ran(conn, cur, statement, *_):
    s = getattr(HELD, "stop", None)
    if s is None: return
    s.n += 1
    if s.n == s.nth and not s.there.is_set(): s.at = statement[:70].replace("\n", " "); s.there.set(); s.go.wait(20)
with app.app_context(): ENGINE = db.engine; sa.event.listen(ENGINE, "after_cursor_execute", _ran)
def waiting():
    with ENGINE.connect() as c: return c.execute(sa.text("select count(*) from pg_stat_activity where datname = current_database() and pid <> pg_backend_pid() and wait_event_type = 'Lock'")).scalar() > 0
def one(s, *a):
    with OWN.connect() as c: return c.execute(s, a).fetchone()
def sql(s, *a):
    with OWN.connect() as c: c.execute(s, a)
ADDR = iter(range(1, 60000))
def far(): n = next(ADDR); return {"REMOTE_ADDR": f"10.{n // 62500}.{n // 250 % 250}.{n % 250 + 1}"}
def song(j):
    try: v = ((j["skribl"] if "skribl" in j else j)["frames"][0].get("music") or {}).get("data")
    except (KeyError, IndexError, TypeError): return "NO DRAWING"
    return v if v is None or v.startswith("data:") else "AN ADDRESS"
class Go:
    def __init__(self):
        n = next(N); self.n, self.raw, self.other, self.odd = n, wav(f"s{n}"), wav(f"o{n}", 20_000), []; k, STORE._kinds = STORE._kinds, ()
        try:
            self.pid = Asks(juno).post("/posts", {"words": "d", "payload": self.sung(self.raw)})["post"]; self.twin = Asks(ana).post("/posts", {"words": "t", "payload": self.sung(self.raw)})["post"] if "twin" in WANTS else None
        finally: STORE._kinds = k
        self.sid = one("select skribl_id from social_posts where public_id = ?", self.pid)[0]; self.want, self.ans = ("there", url(self.raw), None), None
    def sung(self, r, mark=None): d = drawing(lines=[line(mark or VIOLET, (.1, .9), (.9, .9))]); r and d["frames"][0].update(music={"data": url(r), "name": "x", "trimStart": 0, "trimEnd": 2}); return d
    def play(self):
        r = app.test_client().get(f"/api/skribls/{self.sid}", base_url=BASE, environ_base=far())
        if r.status_code == 200 and song(r.get_json()) != url(self.raw): self.odd.append("HEARD " + str(song(r.get_json()))[:30])
        if r.status_code not in (200, 302, 404): self.odd.append(f"play {r.status_code}")
        return r.status_code
    def button(self):
        r = Asks(owner).ask("/running/songs", {"after": 0}); r.status_code == 200 or self.odd.append(f"button {r.status_code}"); return r.status_code
    def _edit(self, r_):
        mark = "#12ab34"; r = Asks(juno).ask(f"/p/{self.pid}/edit", {"payload": self.sung(r_, mark)})
        if r.status_code == 200: self.want = ("there", url(r_) if r_ else None, mark)
        else: self.odd.append(f"edit {r.status_code} {str(r.get_json())[:60]}")
        return r.status_code
    def same(self): return self._edit(self.raw)
    def another(self): return self._edit(self.other)
    def none(self): return self._edit(None)
    def delete(self): r = Asks(juno).ask(f"/p/{self.pid}/delete", {}); self.want = ("gone",); r.status_code == 200 or self.odd.append(f"delete {r.status_code}"); return r.status_code
    def studio(self): r = Asks(juno).ask(f"/p/{self.pid}/studio", {}); self.want = ("draft",); r.status_code == 200 or self.odd.append(f"studio {r.status_code} {str(r.get_json())[:60]}"); return r.status_code
    def answer(self): r = Asks(ben).ask("/posts", {"words": "", "draw_back": self.pid, "payload": drawing(lines=[line("#e00000", (.2, .2), (.5, .2))])}); self.ans = (r.get_json() or {}).get("post"); r.status_code == 200 or self.odd.append(f"draw-back {r.status_code}"); return r.status_code
    def hide(self):
        from skribl import set_post_visibility
        with app.test_request_context("/", base_url=BASE):
            try: set_post_visibility(self.sid, "private", author_id=juno[1]); db.session.commit(); self.want = (*self.want, "private"); return 200
            except Exception as e: db.session.rollback(); self.odd.append("hide " + type(getattr(e, "orig", None) or e).__name__); return 503
    def down(self):
        a = Asks(owner); t = next(iter(a.h.values())); r = a.c.post("/reports/down", data={"kind": "post", "target": self.pid, "csrf": t, "csrf_token": t}, headers=a.h, base_url=BASE); self.want = ("down",); return (r.headers.get("Location") or str(r.status_code))[-9:]
    def twins(self): r = Asks(ana).ask(f"/p/{self.twin}/delete", {}); self.twin = None; r.status_code == 200 or self.odd.append(f"the twin's delete {r.status_code}"); return r.status_code
    def leaves(self):
        from social.accounts import delete_author as _d  # noqa: F401
    def check(self):
        row = one("select skribl_id from social_posts where public_id = ?", self.pid); sid = row and row[0]
        if self.want[0] == "there":
            r = Asks(juno).c.get(f"/api/skribls/{sid}?for=wrap", base_url=BASE); j = r.get_json() if r.status_code == 200 else {}
            if r.status_code != 200 or song(j) != self.want[1] or (self.want[2] and j["skribl"]["frames"][0]["strokes"][0]["color"] != self.want[2]): self.odd.append(f"NOT AS SAVED {r.status_code} {str(song(j))[:20]}")
            if len(self.want) > 3 and app.test_client().get(f"/api/skribls/{sid}", base_url=BASE).status_code != 404: self.odd.append("HIDDEN AND HEARD")
        elif self.want[0] in ("gone", "draft") and one("select count(*) from skribl_posts where public_id = ?", self.sid)[0]: self.odd.append("STILL THERE")
        if self.want[0] == "draft":
            with OWN.connect() as c: d = [json.loads(x[0]) for x in c.execute("select payload_json from skribl_drafts").fetchall()]
            if len(d) != 1 or song(d[0]) != url(self.raw): self.odd.append("THE DRAFT")
            sql("delete from skribl_drafts")
        if self.ans and song(app.test_client().get("/api/skribls/" + one("select skribl_id from social_posts where public_id = ?", self.ans)[0] + "?for=wrap", base_url=BASE).get_json()) != url(self.raw): self.odd.append("THE DRAW-BACK IS NOT SUNG")
        if self.twin and song(app.test_client().get("/api/skribls/" + one("select skribl_id from social_posts where public_id = ?", self.twin)[0] + "?for=wrap", base_url=BASE).get_json()) != url(self.raw): self.odd.append("THE TWIN IS SILENT")
        o = one("select count(*) from skribl_songs s where not exists (select 1 from skribl_post_media m where m.media_key = s.key)")[0]; d = one("select count(*) from skribl_post_media m where not exists (select 1 from skribl_songs s where s.key = m.media_key)")[0]
        if o: self.odd.append("A SONG NOBODY HOLDS"); sql("delete from skribl_songs where not exists (select 1 from skribl_post_media m where m.media_key = skribl_songs.key)")
        if d: self.odd.append("NAMED AND NOT THERE")
        for p, w in ((self.ans, ben), (self.twin, ana), (self.pid, juno)): p and Asks(w).ask(f"/p/{p}/delete", {})
def race(go, held, runs, nth):
    """`held` stopped after its nth statement; `runs` until it ends or waits; then both."""
    st, said = Stop(nth), [None, None]
    def first():
        HELD.stop = st
        try: said[0] = getattr(go, held)()
        except Exception as e: said[0] = type(getattr(e, "orig", None) or e).__name__; go.odd.append(f"{held} {said[0]}")
        finally: HELD.stop = None; st.there.set()
    def second():
        try: said[1] = getattr(go, runs)()
        except Exception as e: said[1] = type(getattr(e, "orig", None) or e).__name__; go.odd.append(f"{runs} {said[1]}")
    a, b = threading.Thread(target=first), threading.Thread(target=second); a.start(); st.there.wait(20); reached = st.at is not None; b.start(); end = time.monotonic() + 8
    while b.is_alive() and not waiting() and time.monotonic() < end: time.sleep(.004)
    time.sleep(.01 if not b.is_alive() else .06); st.go.set(); a.join(40); b.join(40)      # (longer than its patience, where somebody waits)
    return said, reached, st.at
WANTS = os.environ.get("WANTS", ""); FIRST, SECOND, EVERY = os.environ.get("FIRST", "play,button").split(","), os.environ.get("SECOND", "same,another,none,delete,studio,answer,hide,down,play,button").split(","), int(os.environ.get("EVERY", 1)); goes = odd_ = 0
if "twins" in SECOND: WANTS += "twin"
for way in os.environ.get("WAY", "ab,ba").split(","):
    for f in FIRST:
        for s in SECOND:
            held, runs = (f, s) if way == "ab" else (s, f); nth, said, odd = 1, collections.Counter(), {}
            while True:
                go = Go(); r, reached, at = race(go, held, runs, nth); go.check()
                if not reached: break
                said[str(tuple(r))] += 1; goes += 1
                for o in go.odd: odd.setdefault(o, []).append((nth, at)); odd_ += 1
                nth += EVERY
            print(f"{held} stopped after each of its {nth - 1:3} statements, {runs:8} {dict(said)}", ("ODD " + str({k: (len(v), v[:2]) for k, v in odd.items()})) if odd else "", flush=True)
print(goes, "goes, odd", odd_); import namesite; namesite.SRV.shutdown()
