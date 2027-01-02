"""The server killed (-9) at a random moment as the room is given back, and the database's own statement cut off (a terminated backend), again and again; then finished. Every row to the letter, before and after."""
from lib import *
P, MADE = load(); boss = P["boss"]; url = copydb("cold2_moved"); port = int(os.environ.get("PORT", 7200)); rnd = random.Random(int(os.environ.get("SEED", 1))); was = letters(url); print("before", sizes(url))
bad = 0
for k in range(int(os.environ.get("KILLS", 12))):
    b = serve(CHANGE, url, port); out = {}
    def go():
        try: out["o"] = press(b, boss, songs=False)
        except Exception as e: out["o"] = type(e).__name__
    t = threading.Thread(target=go); t.start(); time.sleep(rnd.uniform(.05, 2.5))
    if k % 2: b.stop(9); how = "the server killed"
    else:
        n = q(url, "select pid, left(query, 40), pg_terminate_backend(pid) from pg_stat_activity where datname = current_database() and pid <> pg_backend_pid() and state = 'active' and (query like 'UPDATE skribl%%' or query like 'VACUUM%%')"); how = f"its backend ended {n}"
    t.join(60); now = letters(url); ok = now == was; bad += not ok; o = out.get("o"); print("  ", k + 1, how, "; the page was told", (o if isinstance(o, str) else [(x[1], str(x[2])[:70]) for x in o][-1:]), "; every row the same", ok, sizes(url)["table"], flush=True); b.stop(9)
b = serve(CHANGE, url, port); o = press(b, boss, songs=False); print("finished:", told(o), sizes(url), "; every row the same", letters(url) == was, "; wrong", bad); b.stop(); dropdb(url)
