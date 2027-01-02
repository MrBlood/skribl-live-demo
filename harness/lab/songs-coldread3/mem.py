"""How much memory the FIRST play of an older drawing takes (its song moved by it), on today's live version and on this one; one at a time and N at once, each of another drawing. mem.py"""
from common import *
import rig
port = int(os.environ.get("PORT", 7310))
def peak(s):
    return max(int(next(l for l in open(f"/proc/{w}/status") if l.startswith("VmHWM")).split()[1]) // 1024 for w in s.workers())
def reset(s):
    for w in s.workers(): open(f"/proc/{w}/clear_refs", "w").write("5")
for mb, n in ((2.9, 1), (2.9, 8), (11.5, 1), (11.5, 4)):
    for name, tree in (("live", LIVE), ("this", CHANGE)):
        url = newdb("mem"); migrate(CHANGE, url); P = people(CHANGE, url, ["juno"]); a = serve(LIVE, url, port); sids = [sid_of(url, newpost(a, P["juno"], drawing(i, 1500, music=tune(wav(f"m {i}", int(mb * 1e6 * .75 if mb < 5 else mb * 1e6))))) ) for i in range(n)]; small = sid_of(url, newpost(a, P["juno"], drawing(99, 120))); a.stop()
        s = serve(tree, url, port, SKRIBL_TRUSTED_PROXIES=1); [NOBODY.get(s, f"/api/skribls/{small}", far()) for _ in range(5)]; base = s.rss(); reset(s); codes = []
        T = [threading.Thread(target=lambda i=i: codes.append(NOBODY.get(s, f"/api/skribls/{i}", {**far(), "Accept-Encoding": "gzip"})[0])) for i in sids]; [t.start() for t in T]; [t.join() for t in T]; first = peak(s); reset(s)
        T = [threading.Thread(target=lambda i=i: codes.append(NOBODY.get(s, f"/api/skribls/{i}", {**far(), "Accept-Encoding": "gzip"})[0])) for i in sids]; [t.start() for t in T]; [t.join() for t in T]
        print(f"a song of {mb} MB, {n} at once, {name}: at rest {base} MB; the first play's most {first}, the next one's {peak(s)}; {collections.Counter(codes)}; inside still", q(url, "select count(*) from skribl_posts where position('data:audio' in payload_json::text) > 0")[0][0], flush=True); s.stop(); dropdb(url)
