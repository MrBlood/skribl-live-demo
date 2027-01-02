"""On the slow database: one press of the room's button with the site used (somebody posting every so often, plays, Home), on a fresh copy of the same moved site each time: how much the table holds after, and whose bytes hold the end. often.py <goes> <seconds between posts> [noplays]"""
import os; os.environ["RIG_PG"] = "postgresql://postgres@127.0.0.1:5562"
from lib import *
from ends import owners
P, MADE = load(); boss, juno, ana = P["boss"], P["juno"], P["ana"]; port = int(os.environ.get("PORT", 7230)); every = float(sys.argv[2])
if sys.argv[1] == "template":
    u = rig.PG + "/cold2_tpl"; nolimits(u); s = serve(CHANGE, u, port); print(told(press(s, boss, room=False)), sizes(u)); s.stop(); sys.exit()
for go in range(int(sys.argv[1])):
    name = f"cold2_o_{uuid.uuid4().hex[:6]}"
    for _ in range(30):
        try:
            with psycopg.connect(rig.PG + "/postgres", autocommit=True) as c: c.execute(f'create database "{name}" template {os.environ.get("TPL", "cold2_tpl")} strategy file_copy')
            break
        except psycopg.errors.ObjectInUse: time.sleep(1)
    DBS.append(name); url = f"{rig.PG}/{name}"; b = serve(CHANGE, url, port, SKRIBL_TRUSTED_PROXIES=1); STOP = threading.Event(); posted = []
    sids = [r[0] for r in q(url, "select public_id from skribl_posts")]; rnd = random.Random(go); last = q(url, "select max(id) from skribl_posts")[0][0]
    def asks(fn, rest):
        while not STOP.is_set():
            fn(); time.sleep(rest)
    T = [threading.Thread(target=asks, args=(lambda: posted.append(ana.post(b, "/posts", {"words": "now", "payload": drawing(rnd.random(), 120)}, timeout=600)[0]), every))] + ([] if "noplays" in sys.argv else [threading.Thread(target=asks, args=(lambda: NOBODY.get(b, f"/api/skribls/{rnd.choice(sids)}", {**far(), "Accept-Encoding": "gzip"}, timeout=600), 1.0)), threading.Thread(target=asks, args=(lambda: juno.get(b, "/?feed=everyone", far(), timeout=600), 1.5))])
    [t.start() for t in T]; time.sleep(3); z0 = sizes(url); t = time.monotonic(); o = press(b, boss, songs=bool(os.environ.get("SONGS"))); o = [x for x in o if x[0] == "room"]; took = time.monotonic() - t; z = sizes(url); own = owners(url, 3); off = "Room to give back" in card(b, boss); STOP.set(); [t.join(60) for t in T]
    print(f"go {go + 1}: {z0['table']} -> {z['table']} MB in {took:.0f} s, {len(o)} askings, {sum(x[2]['written'] for x in o)} written; {len(posted)} posted meanwhile; at its end: {own[0]}, {own[1]}; the newest there was as it was pressed {last}; offered again: {off}", flush=True)
    b.stop(); dropdb(url)
