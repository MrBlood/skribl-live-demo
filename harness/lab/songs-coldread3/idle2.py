"""Somebody's session has READ a drawing and is idle in its transaction (read committed: it holds no old view, and it keeps the end of the file from being cut off): how long one press of the button takes, whole, as the page asks it, and what it ends by saying."""
from lib import *
from two import page
P, MADE = load(); boss = P["boss"]; port = int(os.environ.get("PORT", 7215)); url = copydb("c3_moved"); b = serve(CHANGE, url, port); hold = psycopg.connect(url); hold.execute("select count(*), max(length(payload_json::text)) from skribl_posts where id < 20").fetchall(); print(sizes(url), flush=True)
asks, t0 = [], time.monotonic(); goes = 0; before = None
while True:
    t = time.monotonic(); s, j = boss.post(b, "/running/songs", {"tidy": True, "before": before}, timeout=600); asks.append((round(time.monotonic() - t, 1), j["written"], j["left"], j["waits"], round(j["still"] / 1e6))); before = j["before"]; print("   ", asks[-1], flush=True)
    if j["more"]: continue
    goes += 1
    if j["still"] and not j["waits"] and goes < 3: before = None; continue
    break
print(f"one press: {goes} passes, {len(asks)} askings, {time.monotonic() - t0:.0f} s; the longest asking {max(a[0] for a in asks)} s; says", "'The database had it in use just now'" if asks[-1][4] else "given back", sizes(url)); hold.rollback(); hold.close(); out = []; page(b, out, None); print("let go, pressed:", out, sizes(url)); b.stop(); dropdb(url)
