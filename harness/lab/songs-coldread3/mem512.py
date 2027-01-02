"""The web server given what it has live (512 MB, half a processor): N people press Play at once, each on another drawing with a song of MB megabytes, three times over; today's version, and this one once the songs have moved. Is the server still the same process after?
mem512.py MB N[,N...]"""
import os; os.environ["SMALLWEB"] = "1"
from common import *
port = int(os.environ.get("PORT", 7320)); mb = float(sys.argv[1])
for n in map(int, sys.argv[2].split(",")):
    for name, tree in (("live", LIVE), ("this", CHANGE)):
        url = newdb("mem"); migrate(CHANGE, url); P = people(CHANGE, url, ["juno", "boss"], admin=["boss"]); os.environ.pop("SMALLWEB", None); a = serve(CHANGE, url, port, SKRIBL_SONGS_ONCE=0); sids = [sid_of(url, newpost(a, P["juno"], drawing(i, 1500, music=tune(wav(f"m {i}", int(mb * 1e6)))))) for i in range(n)]; a.stop()
        if tree == CHANGE:
            a = serve(CHANGE, url, port)
            k = 0
            while True:
                s_, j = P["boss"].post(a, "/running/songs", {"after": k}); k = j["after"]
                if not j["more"]: break
            a.stop()
        os.environ["SMALLWEB"] = "1"; open("/sys/fs/cgroup/memory/cold3_web/memory.max_usage_in_bytes", "w").write("0"); s = serve(tree, url, port, SKRIBL_TRUSTED_PROXIES=1); w0 = s.workers(); codes = collections.Counter(); lat = []
        def play(i):
            t = time.monotonic()
            try: r = NOBODY.get(s, f"/api/skribls/{i}", {**far(), "Accept-Encoding": "gzip"}, timeout=120)[0]
            except Exception as e: r = type(e).__name__
            codes[r] += 1; lat.append(round(time.monotonic() - t, 1))
        for turn in range(3):
            T = [threading.Thread(target=play, args=(i,)) for i in sids]; [t.start() for t in T]; [t.join() for t in T]; time.sleep(.3)
        print(f"songs of {mb} MB, {n} plays at once, {name}: {dict(codes)}; the longest {max(lat)} s; the most it held {int(open('/sys/fs/cgroup/memory/cold3_web/memory.max_usage_in_bytes').read()) // 2 ** 20} MB; the same process after: {s.workers() == w0}", "| " + open(s.log.name).read().strip()[-90:] if s.workers() != w0 else "", flush=True); s.stop(); dropdb(url)
