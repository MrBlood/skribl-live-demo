"""The same by somebody with no account, by Skribl's own address."""
from lab import *
import resource, logging; logging.disable(logging.CRITICAL)
c = app.test_client(); c.get("/skribl-pad", base_url=BASE); h = {"X-Skribl-CSRF": c.get_cookie("skribl_csrf", domain="localhost").value}
a = wav("anon", 3_000_000); p = drawing(); p["frames"][0]["music"] = tune(a); p["visibility"] = "public"
r = c.post("/api/skribls", json=p, headers=h, base_url=BASE).get_json(); sid, tok = r["id"], r["deleteToken"]
pages = [dict(drawing(lines=MINE)["frames"][0], music={"data": "/media/" + name(a)}) for _ in range(int(os.environ.get("PAGES", "60")))]
r = c.put(f"/api/skribls/{sid}", json={"payload": {**drawing(lines=MINE), "playbackMode": "flip", "fps": 6, "frames": pages}, "deleteToken": tok}, headers=h, base_url=BASE)
print("changed by its key:", r.status_code, (r.get_json() or {}).get("id"), (r.get_json() or {}).get("error")); new = r.get_json()["id"]
was = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024
r = app.test_client().get(f"/api/skribls/{new}", base_url=BASE)
print("asked for once:", r.status_code, len(r.data) // 10**6, "MB; memory at most", was, "->", resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024, "MB")
N.SRV.shutdown()
