"""Every script and style of ours at the live site against the same file served here. Read only, nothing sent.
   livefiles.py REPO [LOCAL_BASE] [LIVE_BASE]"""
import concurrent.futures as cf, hashlib, subprocess, sys, time, urllib.request
repo = sys.argv[1]
local = sys.argv[2] if len(sys.argv) > 2 else "http://127.0.0.1:5001"
live = sys.argv[3] if len(sys.argv) > 3 else "https://blooby.app"
names = subprocess.check_output(["git", "-C", repo, "ls-files", "skribl/static", "social/static"], text=True).split("\n")
urls = []
for n in names:
    if not n.endswith((".js", ".css")):
        continue
    if n.startswith("skribl/static/"):
        urls.append("/static/skribl/" + n[len("skribl/static/"):])
    else:
        urls.append("/social/static/" + n[len("social/static/"):])

def get(base, u):
    for k in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(base + u, headers={"User-Agent": "Mozilla/5.0", "Accept-Encoding": "identity"}), timeout=40) as r:
                return r.status, r.read()
        except urllib.error.HTTPError as e:
            return e.code, b""
        except Exception as e:
            err = e
            time.sleep(1.5 * (k + 1))
    return "ERR " + repr(err)[:80], b""

def one(u):
    a, b = get(local, u), get(live, u)
    return u, a, b
same = 0
bad = []
with cf.ThreadPoolExecutor(8) as ex:
    for u, a, b in ex.map(one, urls):
        if a[0] == 200 and b[0] == 200 and a[1] == b[1]:
            same += 1
        else:
            bad.append((u, a[0], len(a[1]), b[0], len(b[1])))
print("%d of %d scripts and styles are the same" % (same, len(urls)))
for x in bad:
    print("  DIFFERENT", x)
