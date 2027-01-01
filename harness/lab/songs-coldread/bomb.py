"""A drawing of many pages that name the one song it has, by its address: how large is it, kept and handed out?"""
from lab import *
import resource, tracemalloc
PAGES = int(os.environ.get("PAGES", "20")); SIZE = int(os.environ.get("SIZE", "3000000"))
a = wav("bomb", SIZE)
pid = with_song(a)
adr = "/media/" + name(a)
pages = [dict(drawing(lines=MINE)["frames"][0], music={"data": adr, "name": "x"}) for _ in range(PAGES)]
body = {"payload": {**drawing(lines=MINE), "playbackMode": "flip", "fps": 6, "frames": pages}}
sent = len(json.dumps(body))
r = Asks(juno).ask(f"/p/{pid}/edit", body)
print("the change:", r.status_code, r.get_json(), "sent", sent, "bytes")
sid = sid_of(pid)
print("kept:", one("select length(cast(payload_json as text)) from skribl_posts where public_id = ?", sid)[0], "bytes")
rss = lambda: resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024
was = rss(); t = time.time()
r = Asks(None).c.get(f"/api/skribls/{sid}", base_url=BASE)
print(f"{PAGES} pages, a {SIZE/1e6:g} MB song: asked by somebody signed out: {r.status_code}, {len(r.data)/1e6:.0f} MB answered in {time.time()-t:.1f} s; the server's memory at its most: {was} MB before, {rss()} MB after")
N.SRV.shutdown()
