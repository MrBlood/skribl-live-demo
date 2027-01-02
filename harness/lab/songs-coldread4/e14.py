"""THE WEB PROCESS KILLED (-9) HALFWAY through the room, several times over; then pressed to the end. Every drawing the same; nothing left open behind it."""
from base import *
import signal
port = 7530; u = fresh("webkill"); P = people(CHANGE, u, ["boss"], admin=["boss"]); ids = bulk(u, [350_000] * 260 + [9_000_000] * 3); gone(u, [i for n, i in enumerate(ids) if n % 8 >= 3 and n < 260], sweep=False); was = dict(q(u, "select id, md5(p::text) from skribl_posts p")); print(sizes(u)["table"], "MB"); r = random.Random(3)
b = serve(CHANGE, u, port)
for go in range(5):
    out = []
    def go_():
        try: out.append(press(b, P["boss"], songs=False))
        except Exception as e: out.append(type(e).__name__)
    t = threading.Thread(target=go_); t.start(); time.sleep(r.uniform(.15, 1.0)); [os.kill(w, signal.SIGKILL) for w in b.workers()]; t.join(60); time.sleep(.2)
    left = q(u, "select state, left(query, 40) from pg_stat_activity where datname = current_database() and pid <> pg_backend_pid()"); print("   killed", go + 1, out, sizes(u)["table"], "MB; still there at the database:", left, flush=True)
    for _ in range(100):
        try:
            if get(b, "/healthz")[0] in (200, 503): break
        except Exception: time.sleep(.2)
print("pressed to the end:", told(press(b, P["boss"], songs=False))[len("songs: 0 askings, 0 moved, left -; "):], sizes(u)["table"], "MB; the same", dict(q(u, "select id, md5(p::text) from skribl_posts p")) == was); b.stop(); dropdb(u)
