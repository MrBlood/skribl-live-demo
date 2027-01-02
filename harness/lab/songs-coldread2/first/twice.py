"""'Give it back' pressed in a second tab (or again, because the first answer was lost) while the first is still at it, and pressed again as its page asks: what each press is told, and how long nobody can see a drawing in all."""
import pickle
from rig import *
from day import copydb
P, MADE = pickle.load(open(WORK + "/day.pkl", "rb")); boss = P["boss"]; url = copydb(); b = serve(CHANGE if os.environ.get("TREE", "change") == "change" else WORK + "/trees/" + os.environ["TREE"], url, 7290); at = 0
while True:
    s, j = boss.post(b, "/running/songs", {"after": at}); at = j["after"]
    if not j["more"]: break
size = lambda: q(url, "select pg_database_size(current_database()) >> 20")[0][0]; print("moved;", size(), "MB"); sid = q(url, "select public_id from skribl_posts limit 1")[0][0]
T0, SAID, STOP, DARK = time.monotonic(), [], threading.Event(), []
def press(who, wait=0, until_ok=False):
    time.sleep(wait)
    while True:
        t = time.monotonic(); s, j = boss.post(b, "/running/songs", {"tidy": True}); SAID.append((who, round(t - T0, 1), round(time.monotonic() - T0, 1), j.get("ok")))
        if j.get("ok") or not until_ok: break
        time.sleep(3)
def eye():
    while not STOP.is_set():
        t = time.monotonic(); get(b, f"/s/{sid}/poster?w=s", timeout=300); d = time.monotonic() - t
        if d > 1: DARK.append((round(t - T0, 1), round(d, 1)))
        time.sleep(.2)
e = threading.Thread(target=eye); e.start(); time.sleep(.5); ts = [threading.Thread(target=press, args=("the first tab",)), threading.Thread(target=press, args=("the second tab", 1, True))]; [t.start() for t in ts]; [t.join() for t in ts]; time.sleep(1); STOP.set(); e.join()
print("who pressed, from, to, and was told it was done:", *sorted(SAID, key=lambda x: x[1]), sep="\n   "); print("a picture waited (from, for so many seconds):", DARK, "; in all", round(sum(d for _, d in DARK), 1), "s;", size(), "MB")
