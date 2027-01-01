"""Ordinary use today, each person in two tabs at once (so they meet themselves too), others playing: what is refused, and what is left that nobody has?"""
from lab import *
import collections, re, logging; logging.disable(logging.CRITICAL)
import social.accounts as acc
why = collections.Counter(); _r = acc._resting
def resting(j):
    from flask import request
    t = str(sys.exc_info()[1]).replace("\n", " "); m = re.search(r"\(psycopg\.errors\.(\w+)\)", t); w = re.search(r"\[SQL: (.{0,60})", t); why[(request.path.rsplit("/", 1)[-1], m.group(1) if m else t[:70], w.group(1) if w else "")] += 1; return _r(j)
acc._resting = resting
SEC = float(os.environ.get("SEC", "24")); WHO = [juno, owner] + [person(h, h.title()) for h in ("ana", "ben", "cleo", "dot")]; stat = collections.Counter(); stop = time.time() + SEC; mine = {w[1]: [] for w in WHO}; lock = threading.Lock(); raw = [wav(f"h{i}", 300_000) for i in range(3)]
with inside():
    for i in range(30): w = WHO[i % 6]; mine[w[1]].append(with_song(raw[i % 3], who=w, words=f"o{i}"))
def maker(w, tab):
    rnd = random.Random(w[1] + str(tab)); c = Asks(w)
    while time.time() < stop:
        op = rnd.choice(["post", "edit", "edit", "words", "delete", "told", "gallery", "back"]); pool = list(mine[w[1]]); d = drawing(lines=MINE)
        if rnd.random() < .5: d["frames"][0]["music"] = tune(rnd.choice(raw))
        if op == "post" and len(pool) < 7: r = c.ask("/posts", {"words": "n", "payload": d})
        elif op == "back" and len(pool) < 7: x = rnd.choice(WHO); r = c.ask("/posts", {"words": "", "draw_back": rnd.choice(mine[x[1]] or ["x"]), "payload": drawing(lines=MINE)})
        elif op == "delete" and len(pool) > 3: pid = rnd.choice(pool); r = c.ask(f"/p/{pid}/delete", {}); mine[w[1]] = [p for p in mine[w[1]] if p != pid]
        elif op in ("edit", "words", "told", "gallery") and pool: pid = rnd.choice(pool); r = c.ask(f"/p/{pid}/" + {"words": "edit"}.get(op, op), {"edit": {"payload": d}, "words": {"words": f"w {rnd.random()}", "payload": d}, "told": {"told": f"a house {rnd.random()}"}, "gallery": {"gallery": rnd.random() < .5}}[op])
        else: continue
        if op in ("post", "back") and r.status_code == 200: mine[w[1]].append(r.get_json()["post"])
        stat[(op, r.status_code)] += 1
        if r.status_code in (400, 404): j_ = r.get_json() or {}; why[(op, r.status_code, str(j_.get("error")) + " " + str(j_.get("why") or ""))] += 1
        time.sleep(rnd.uniform(0, .08))
def watcher(n):
    rnd = random.Random(n); c = app.test_client(); k = 0
    while time.time() < stop:
        k += 1; pids = [p for v in list(mine.values()) for p in v]; got = one("select skribl_id from social_posts where public_id = ?", rnd.choice(pids))
        if got: stat[("play", c.get(f"/api/skribls/{got[0]}", base_url=BASE, environ_base={"REMOTE_ADDR": f"10.{n}.{k % 250}.{k // 250 + 1}"}).status_code)] += 1
ts = [threading.Thread(target=maker, args=(w, t)) for w in WHO for t in (0, 1)] + [threading.Thread(target=watcher, args=(n,)) for n in range(1, 4)]; [t.start() for t in ts]; [t.join() for t in ts]
wr = sum(n for (a, c), n in stat.items() if a != "play"); ref = sum(n for (a, c), n in stat.items() if a != "play" and c >= 500)
print(TREE.rsplit("/", 1)[-1], wr, "writes,", ref, "refused (5xx)", {f"{a} {c}": n for (a, c), n in sorted(stat.items())})
for k, v in why.most_common(6): print("    ", v, k)
loose = [r for r in rows("select public_id, length(cast(payload_json as text)) from skribl_posts where replaced_by is null") if not one("select 1 from social_posts where skribl_id = ?", r[0])]
print("     drawings in no post:", len(loose), "| posts naming a drawing that isn't there:", one("select count(*) from social_posts p where p.skribl_id is not null and not exists (select 1 from skribl_posts s where s.public_id = p.skribl_id)")[0], "| posts naming an earlier version:", one("select count(*) from social_posts p join skribl_posts s on s.public_id = p.skribl_id where s.replaced_by is not null")[0])
if SkriblSong: print("     songs nobody holds", len(orphans()))
N.SRV.shutdown()
