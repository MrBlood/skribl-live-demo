"""Six long drawings (200,000 points) with a song of 3 MB of their own, three with a photo too, and three long ones without a song, put on the day's site by MAIN over HTTP. Kept in mine/work/long.pkl"""
import sys, os
sys.path.insert(0, "/tmp/claude-0/s/687834978695/scratchpad/reader")
os.environ["KEEP"] = "1"
from lib import *
url = rig.PG + "/c4_day"
P, MADE = load()
a = serve(LIVE, url, 7010)
L = {}
for k in range(9):
    w = ["juno", "ana", "ben"][k % 3]
    p = drawing(9000 + k, 199_980, **({"music": tune(wav(f"long {k}", 3_000_000))} if k < 6 else {}), **({"photo": jpeg(f"long {k}", 700)} if k % 2 == 0 else {}))
    t = time.time(); pid = newpost(a, P[w], p, f"long {k}"); print(k, pid, round(time.time() - t, 1), "s", flush=True)
    L[k] = (pid, w)
a.stop()
pickle.dump(L, open("mine/work/long.pkl", "wb"))
print(q(url, "select id, has_audio, pg_column_size(payload_json), octet_length(payload_json::text) from skribl_posts order by id desc limit 9"))
