"""Somebody deletes their account while five others play, like, comment on, repost and draw back on what they made. Nothing held."""
from lab import *
import collections, re, logging; logging.disable(logging.CRITICAL)
import social.accounts as acc
why = collections.Counter(); _r = acc._resting
def resting(j):
    from flask import request
    t = str(sys.exc_info()[1]).replace("\n", " "); m = re.search(r"\(psycopg\.errors\.(\w+)\)", t); w = re.search(r"\[SQL: (.{0,56})", t); why[(request.path.rsplit("/", 1)[-1], m.group(1) if m else t[:60], w.group(1) if w else "")] += 1; return _r(j)
acc._resting = resting
OTH = [juno, owner] + [person(h, h.title()) for h in ("ana", "ben", "cleo")]; said, oth, took = collections.Counter(), collections.Counter(), []; t00 = time.time(); n = 0
while time.time() - t00 < float(os.environ.get("SEC", "30")):
    n += 1; who = person(f"lv{n}", f"Lv {n}"); pids = []
    for k in range(6): pids.append(with_song(wav(f"lv {n} {k % 3}", 300_000), who=who) if k % 2 else Asks(who).post("/posts", {"words": f"p{k}", "payload": drawing()})["post"])
    Asks(who).post(f"/p/{pids[0]}/edit", {"payload": drawing(lines=MINE)}); sids = [sid_of(p) for p in pids]; stop = threading.Event(); go = threading.Event()
    def other(w, i):
        rnd = random.Random(n * 31 + i); c = Asks(w); go.wait(); k = 0
        while not stop.is_set():
            k += 1; j = rnd.randrange(6); op = rnd.choice(["play", "play", "like", "comments", "repost", "back"])
            if op == "play": r = c.c.get(f"/api/skribls/{sids[j]}", base_url=BASE, environ_base={"REMOTE_ADDR": f"10.{i + 1}.{n % 250}.{k % 250 + 1}"})
            elif op == "back": r = c.ask("/posts", {"words": "", "draw_back": pids[j], "payload": drawing(lines=MINE)})
            else: r = c.ask(f"/p/{pids[j]}/{op}", {"like": {"liked": True}, "comments": {"words": "nice"}, "repost": {"reposted": True}}[op])
            oth[(op, r.status_code)] += 1
    ts = [threading.Thread(target=other, args=(w, i)) for i, w in enumerate(OTH)]; [t.start() for t in ts]; go.set(); time.sleep(random.Random(n).uniform(.02, .25)); t = time.time()
    with app.test_request_context("/", base_url=BASE):
        from sqlalchemy import exc
        try: acc.delete_person(db.session, who[0]); db.session.commit(); said["gone"] += 1
        except exc.SQLAlchemyError as e: db.session.rollback(); said[type(e.orig).__name__ if getattr(e, "orig", None) else type(e).__name__] += 1
    took.append(time.time() - t); stop.set(); [t_.join() for t_ in ts]
print(TREE.rsplit("/", 1)[-1], n, "left:", dict(said), "longest", round(max(took), 2), "s | the others:", {f"{a} {b}": c for (a, b), c in sorted(oth.items())}); [print("    ", v, k) for k, v in why.most_common(5)]
if SkriblSong: print("     songs nobody holds", len(orphans()))
N.SRV.shutdown()
