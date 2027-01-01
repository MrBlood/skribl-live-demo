"""Drawings whose song is odd, as rows from before today's checks could be: played twice, and the button pressed."""
from lab import *
import logging; logging.disable(logging.CRITICAL)
def planted(change):
    with inside(): pid = with_song(wav("odd"))
    sid = sid_of(pid)
    with app.app_context():
        row = db.session.execute(sa.select(SkriblPost).where(SkriblPost.public_id == sid)).scalar_one()
        p = json.loads(json.dumps(row.payload_json)); change(p); row.payload_json = p; db.session.commit()
    return pid, sid
def music(j):
    s = (j or {}).get("skribl") or {}; f = s.get("frames")
    m = ((f[0] if isinstance(f, list) and f and isinstance(f[0], dict) else {}) or {}).get("music") or s.get("music")
    d = m.get("data") if isinstance(m, dict) else m
    return None if d is None else str(d)[:44] + f"...({len(str(d))})"
CASES = {
 "a base64 that isn't whole": lambda p: p["frames"][0]["music"].update(data="data:audio/wav;base64,UklGRg"),
 "a kind nobody lists (audio/x-aiff)": lambda p: p["frames"][0]["music"].update(data=url(b"FORM" + b"x" * 3000, "audio/x-aiff")),
 "audio/3gpp": lambda p: p["frames"][0]["music"].update(data=url(b"xxxxftyp3gp" + b"x" * 3000, "audio/3gpp")),
 "a photo that says it is sound": lambda p: p["frames"][0].update(photo={"data": url(wav("ph", 500))}),
 "music a list": lambda p: p["frames"][0].update(music=[1]),
 "frames with a null in it": lambda p: p["frames"].append(None),
 "music at the top and not a dict": lambda p: p.update(music="x"),
 "empty data url": lambda p: p["frames"][0]["music"].update(data="data:audio/wav;base64,"),
 "not base64, percent encoded": lambda p: p["frames"][0]["music"].update(data="data:audio/wav,RIFF%00"),
}
made = {}
for k, f in CASES.items():
    pid, sid = planted(f); made[k] = sid; out = []
    for _ in range(3):
        try:
            r = Asks(owner).c.get(f"/api/skribls/{sid}", base_url=BASE); out.append((r.status_code, music(r.get_json(silent=True))))
        except Exception as e:
            out.append(type(e).__name__ + ": " + str(e)[:80])
    print(f"{k}\n   ", *out, sep="\n    ")
print("songs", rows("select substr(key,60), size from skribl_songs")); print("orphans", orphans())
N.SRV.shutdown()
