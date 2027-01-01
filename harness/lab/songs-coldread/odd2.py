"""One malformed song among older ones, and one whose has_audio is set but which holds no song to move: what the button does."""
from lab import *
import logging; logging.disable(logging.CRITICAL)
from skribl import songs_inside
def older(seed, change=None):
    with inside(): pid = with_song(wav(seed))
    if change:
        with app.app_context():
            row = db.session.execute(sa.select(SkriblPost).where(SkriblPost.public_id == sid_of(pid))).scalar_one()
            p = json.loads(json.dumps(row.payload_json)); change(p); row.payload_json = p; db.session.commit()
    return pid
for i in range(3): older(f"ok {i}")
bad = older("bad", lambda p: p["frames"][0]["music"].update(data="data:audio/wav;base64,UklGRg"))
for i in range(3): older(f"ok after {i}")
def press():
    at, out = 0, []
    for _ in range(6):
        try:
            r = Asks(owner).ask("/running/songs", {"after": at}); j = r.get_json(silent=True)
        except Exception as e:
            out.append(type(e).__name__); break
        out.append((r.status_code, j and {k: j.get(k) for k in ("moved", "after", "left", "more")}))
        if r.status_code != 200 or not j["more"]: break
        at = j["after"]
    return out
print("inside before", one("select count(*) from skribl_posts where has_audio")[0]); print("pressed:", press()); print("pressed again:", press())
print("songs in the table after two presses:", one("select count(*) from skribl_songs")[0])
# mended, and then one that says it has sound and has none of a kind that is moved
with app.app_context():
    row = db.session.execute(sa.select(SkriblPost).where(SkriblPost.public_id == sid_of(bad))).scalar_one()
    p = json.loads(json.dumps(row.payload_json)); p["frames"][0]["music"]["data"] = "blob:https://blooby.app/1234"; row.payload_json = p; db.session.commit()
print("one with has_audio and nothing to move:", press(), press())
N.SRV.shutdown()
