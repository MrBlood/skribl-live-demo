"""An older drawing played for the first time (or moved by the button) in the same moment as everything else anybody can do to it, or to another drawing with the same song: GOES of each, on real servers, each act begun at a random moment
within SPREAD of the other. What each was answered, what stands afterwards, and what is left that nobody holds."""
import collections, hashlib
from rig import *
GOES, SPREAD, PORT, SEED, SONG = int(os.environ.get("GOES", 30)), float(os.environ.get("SPREAD", .12)), int(os.environ.get("PORT", 7210)), int(os.environ.get("SEED", 1)), int(os.environ.get("SONG", 400_000))
url = newdb("pairs"); migrate(LIVE, url); live = serve(LIVE, url, PORT, SKRIBL_TRUSTED_PROXIES=1); ch = serve(LIVE if os.environ.get("ONLYLIVE") else os.environ.get("TREE2") or CHANGE, url, PORT + 1, SKRIBL_TRUSTED_PROXIES=1); P = people(CHANGE, url, ["boss", "juno", "ana", "ben"], admin=["boss"]); boss, juno, ana, ben = (P[x] for x in ("boss", "juno", "ana", "ben"))
rnd = random.Random(SEED); N = iter(range(10 ** 6))
LEAVE = subprocess.Popen([PY, "-c", """
import os, sys, json
sys.path.insert(0, os.getcwd())
from app import app, db
from social.accounts import delete_person
from social.models import Person, new_person_id, utcnow
import social.security as security, hmac, hashlib
print("ready", flush=True)
for l in sys.stdin:
    a = json.loads(l)
    if "make" in a:
        with app.app_context():
            p = Person(public_id=new_person_id(), handle=a["make"], handle_key=a["make"], display_name=a["make"], user_handle=os.urandom(32), session_gen=1, age_confirmed_at=utcnow()); db.session.add(p); db.session.commit(); v = [p.id, p.public_id]
        with app.test_request_context("/"):
            sid = "rig-" + v[1][-12:]; v += [security.COOKIE + "=" + security.site().serializer.dumps({"s": sid, "p": v[1], "g": 1}), security.CSRF_HEADER, security._b64(hmac.new(security.site().key, ("csrf|" + sid).encode(), hashlib.sha256).digest())]
        print(json.dumps(v), flush=True)
    else:
        with app.test_request_context("/"):
            try: delete_person(db.session, a["leave"]); db.session.commit(); print('"gone"', flush=True)
            except Exception as e: db.session.rollback(); print(json.dumps("REFUSED " + type(getattr(e, "orig", None) or e).__name__), flush=True)
"""], cwd=CHANGE, env=env_for(url), stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True); assert "ready" in LEAVE.stdout.readline()
def tell(**a): LEAVE.stdin.write(json.dumps(a) + "\n"); LEAVE.stdin.flush(); return json.loads(LEAVE.stdout.readline())
def sha(b): return hashlib.sha256(b).hexdigest()
def song(d):
    try: m = (d["skribl"] if "skribl" in d else d)["frames"][0].get("music") or {}
    except (KeyError, TypeError, IndexError): return "NO DRAWING"
    v = m.get("data"); return None if not v else sha(base64.b64decode(v.partition(",")[2])) if v.startswith("data:") else "AN ADDRESS"
class Go:
    def __init__(self, who=juno):
        n = next(N); self.n, self.who = n, who; self.raw, self.other = wav(f"{SEED} pair {n}", SONG), wav(f"{SEED} other {n}", 60_000); self.pid = newpost(live, who, drawing(n, 60, music=tune(self.raw)), "d"); self.sid = sid_of(url, self.pid); self.want = ("there", sha(self.raw), None); os.environ.get("NOINKS") and q(url, "update skribl_posts set inks = null, on_photo = true where public_id = %s", self.sid)
        self.twin = newpost(live, ana, drawing(n + 1, 60, music=tune(self.raw)), "twin"); self.twinsid = sid_of(url, self.twin); self.twinwant = sha(self.raw); self.odd = []
    # what anybody can do
    def play(self, more="", sid=None):
        s, h, d = NOBODY.get(ch, f"/api/skribls/{sid or self.sid}{more}", far())
        if s == 200 and song(json.loads(d)) != sha(self.raw): self.odd.append(("HEARD", song(json.loads(d))))
        if s not in (200, 302, 404): self.odd.append(("play", s))
        return f"play {s}"
    def play_edit(self): return self.play("?for=edit")
    def playlive(self):
        s, h, d = NOBODY.get(live, f"/api/skribls/{self.sid}", far()); s == 200 and song(json.loads(d)) != sha(self.raw) and self.odd.append(("HEARD ON LIVE", song(json.loads(d)))); return f"play on live {s}"
    def button(self):
        at = 0
        while True:
            s, j = boss.post(ch, "/running/songs", {"after": at})
            if s != 200: self.odd.append(("button", s, j)); break
            at = j["after"]
            if not j["more"]: break
        return f"button {s}"
    def _edit(self, srv, k):
        raw_, mark = {"same": self.raw, "another": self.other, "none": None}[k], "#%06x" % (self.n + 1); p = drawing(self.n, 60, **({"music": tune(raw_)} if raw_ else {}))
        for x in p["frames"][0]["strokes"]: x["color"] = mark
        s, j = self.who.post(srv, f"/p/{self.pid}/edit", {"payload": p})
        if s == 200: self.want = ("there", sha(raw_) if raw_ else None, mark)
        else: self.odd.append(("edit refused", s, str(j)[:80]))
        return f"edit {s}"
    def edit_same(self): return self._edit(ch, "same")
    def edit_another(self): return self._edit(ch, "another")
    def edit_none(self): return self._edit(ch, "none")
    def edit_live(self): return self._edit(live, "same")
    def delete(self, srv=None):
        s, j = self.who.post(srv or ch, f"/p/{self.pid}/delete", {}); self.want = ("gone",) if s == 200 else self.want; s == 200 or self.odd.append(("delete refused", s, str(j)[:80])); return f"delete {s}"
    def delete_live(self): return self.delete(live)
    def studio(self):
        s, j = self.who.post(ch, f"/p/{self.pid}/studio", {}); self.want = ("draft",) if s == 200 else self.want; s == 200 or self.odd.append(("studio refused", s, str(j)[:80])); return f"studio {s}"
    def answer(self):
        s, j = ben.post(ch, "/posts", {"words": "", "draw_back": self.pid, "payload": drawing(self.n, 30)}); self.ans = j["post"] if s == 200 else None; s == 200 or self.odd.append(("draw-back refused", s, str(j)[:80])); return f"draw-back {s}"
    def wrap(self):
        s, j = skribl(ch, self.who, {"wrap": None, "thumbnail": CARD}, "PUT", f"/api/skribls/{self.sid}/wrap"); s == 200 or self.odd.append(("wrap refused", s, str(j)[:80])); return f"wrap {s}"
    def hide(self):
        s, j = skribl(ch, self.who, {"visibility": "public"}, "PATCH", f"/api/skribls/{self.sid}"); s == 200 or self.odd.append(("who sees it refused", s)); return f"who sees it {s}"
    def down(self):
        s, h, d = raw(ch, "POST", "/reports/down", f"kind=post&target={self.pid}&csrf={boss.token}&csrf_token={boss.token}".encode(), boss.h({"Content-Type": "application/x-www-form-urlencoded"})); self.want = ("down",); return f"taken down {h.get('Location', s)[-10:]}"
    def report(self):
        s, j = skribl(ch, NOBODY, {"reason": REASON}, "POST", f"/api/skribls/{self.sid}/report", **far()); s in (200, 201, 202, 204, 404) or self.odd.append(("report refused", s, str(j)[:80])); return f"report {s}"
    def leaves(self):
        r = tell(leave=self.who.rowid); self.want = ("gone",) if r == "gone" else self.want; r == "gone" or self.odd.append(("leaving", r)); return f"leaves {r}"
    def twin_delete(self): s, j = ana.post(ch, f"/p/{self.twin}/delete", {}); self.twinwant = "gone" if s == 200 else self.twinwant; s == 200 or self.odd.append(("the twin's delete refused", s)); return f"twin's delete {s}"
    def twin_play(self): return self.play(sid=self.twinsid).replace("play", "twin's play")
    def twin_edit(self):
        s, j = ana.post(ch, f"/p/{self.twin}/edit", {"payload": drawing(1, 60, music=tune(self.other))}); self.twinwant = sha(self.other) if s == 200 else self.twinwant; s == 200 or self.odd.append(("the twin's edit refused", s)); return f"twin's edit {s}"
    def post_same(self): s, j = ben.post(ch, "/posts", {"words": "n", "payload": drawing(2, 60, music=tune(self.raw))}); self.third = j["post"] if s == 200 else None; s == 200 or self.odd.append(("a post of the same song refused", s)); return f"post of the same {s}"
    def check(self):
        sid = (q(url, "select skribl_id from social_posts where public_id = %s", self.pid) or [[None]])[0][0]
        if self.want[0] == "there":
            s, h, d = NOBODY.get(ch, f"/api/skribls/{sid}?for=wrap"); j = json.loads(d) if s == 200 else {}
            if s != 200 or song(j) != self.want[1] or (self.want[2] and j["skribl"]["frames"][0]["strokes"][0]["color"] != self.want[2]): self.odd.append(("NOT AS SAVED", s, song(j), self.want))
        elif self.want[0] == "gone" and q(url, "select 1 from skribl_posts where public_id = %s", self.sid): self.odd.append(("STILL THERE",))
        elif self.want[0] == "draft":
            dr = q(url, "select payload_json from skribl_drafts where user_id = %s", self.who.pid)
            if len(dr) != 1 or song(dr[0][0]) != sha(self.raw): self.odd.append(("THE DRAFT", len(dr), dr and song(dr[0][0])))
            q(url, "delete from skribl_drafts")
        elif self.want[0] == "down" and NOBODY.get(ch, f"/api/skribls/{sid}")[0] != 404: self.odd.append(("TAKEN DOWN AND THERE",))
        if getattr(self, "ans", None):
            s, h, d = NOBODY.get(ch, f"/api/skribls/{sid_of(url, self.ans)}?for=wrap")
            if s != 200 or song(json.loads(d)) is None or "ADDR" in str(song(json.loads(d))): self.odd.append(("THE DRAW-BACK IS SILENT", s))
        t = q(url, "select skribl_id from social_posts where public_id = %s", self.twin)
        if self.twinwant != "gone" and (not t or song(json.loads(NOBODY.get(ch, f"/api/skribls/{t[0][0]}?for=wrap")[2])) != self.twinwant): self.odd.append(("THE TWIN IS SILENT",))
        if getattr(self, "third", None) and song(json.loads(NOBODY.get(ch, f"/api/skribls/{sid_of(url, self.third)}?for=wrap")[2])) != sha(self.raw): self.odd.append(("THE THIRD IS SILENT",))
        for _ in range(8):
            o = orphans(url)
            if not o: break
            time.sleep(.1)
        if o: self.odd.append(("A SONG NOBODY HOLDS", len(o))); q(url, "delete from skribl_songs s where not exists (select 1 from skribl_post_media m where m.media_key = s.key)")
        if dangling(url): self.odd.append(("NAMED AND NOT THERE",))
sys.path.insert(0, CHANGE); import importlib.util as _u
REASON = re.search(r'REPORT_REASONS[^"]*"(\w+)"', open(CHANGE + "/skribl/core.py").read()).group(1)
PAIRS = [a.split("+") for a in (os.environ.get("PAIRS") or "play+edit_same,play+edit_another,play+edit_none,play+delete,play+studio,play+answer,play+wrap,play+hide,play+down,play+leaves,play+play+play,play+button,button+edit_same,button+edit_another,button+delete,button+studio,button+answer,button+wrap,button+leaves,button+button,button+down,"
         "play+twin_delete,play+twin_play,play+twin_edit,play+post_same,button+post_same,button+twin_delete,play+delete+twin_delete,play+twin_play+delete+twin_delete,play+edit_live,play+delete_live,playlive+play+edit_another,play_edit+edit_same,play+wrap+delete,play+studio+post_same").split(",")]
bad_all = 0
for pair in PAIRS:
    said, odd, long_ = collections.Counter(), collections.Counter(), 0
    for g in range(GOES):
        who = juno
        if "leaves" in pair: v = tell(make=f"l{next(N)}"); who = Who("leaver", v[1], v[2], v[3], v[4], v[0])
        go = Go(who); out = [None] * len(pair); lates = [rnd.uniform(0, SPREAD) for _ in pair]; B = threading.Barrier(len(pair))
        def run(i, what):
            B.wait(); time.sleep(lates[i]); t = time.monotonic()
            try: out[i] = getattr(go, what)()
            except Exception as e: out[i] = what + " " + type(e).__name__; go.odd.append((what, type(e).__name__, str(e)[:100]))
            lates[i] = time.monotonic() - t
        ts = [threading.Thread(target=run, args=(i, w)) for i, w in enumerate(pair)]; [t.start() for t in ts]; [t.join(60) for t in ts]; long_ = max(long_, *lates); go.check()
        for o in out: said[o] += 1
        for o in go.odd: odd[str(o)[:160]] += 1
        for p_, w_ in ((go.pid, go.who), (go.twin, ana), (getattr(go, "ans", None), ben), (getattr(go, "third", None), ben)):
            if p_ and go.who is not None: w_.post(ch, f"/p/{p_}/delete", {})
    bad_all += sum(odd.values()); print(f"{' + '.join(pair):38} {GOES} goes; longest {long_:.2f} s; {dict(said)}", "; ODD " + str(dict(odd)) if odd else "", flush=True)
print("odd in all:", bad_all); print(open(ch.log.name).read()[-800:]); LEAVE.kill()
