"""The room given back: what if the table is busy just then? And what if the songs were all moved by being played?"""
from lab import *
import logging, psycopg; logging.disable(logging.CRITICAL)
def room():
    h = Asks(owner).page("/running"); import re
    return re.search(r"The database holds [\d.,]+ \w+", h).group(0), "the button is there" if "data-songs-go" in h else "no button", (re.search(r"Empty, and used again before it grows</b>\s*<span>([^<]+)", h) or [0, "no Empty line"])[1]
with inside():
    for i in range(12): with_song(wav(f"g{i % 2}", 2_500_000), words=f"older {i}")
print("before:", room())
at = 0
while True:
    j = Asks(owner).ask("/running/songs", {"after": at}).get_json(); at = j["after"]
    if not j["more"]: break
print("moved:", j)
busy = psycopg.connect(OWN.url); busy.execute("select id from skribl_posts limit 1").fetchone()      # (somebody's request, still going: it has read one drawing's id)
t = time.time(); out = {}
def someone():
    time.sleep(.5); t2 = time.time(); out["somebody else's Home"] = (Asks(juno).c.get("/", base_url=BASE).status_code, round(time.time() - t2, 1))
th = threading.Thread(target=someone); th.start()
r = Asks(owner).ask("/running/songs", {"tidy": True}); print("give it back:", r.get_json(), round(time.time() - t, 1), "s"); th.join(); print(out)
busy.rollback(); busy.close()
print("the page after, the table free again:", room())
N.SRV.shutdown()
