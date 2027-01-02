"""skribl.storage.backfill_media, the older way to move media, which now moves songs too where they are kept once (it did nothing on what is live): run on a site with people on it, one of them saving a change, wrapping it again, or taking a
song out, between its reading of a drawing and its writing of it back."""
import os, sys
sys.path.insert(0, "/tmp/claude-0/s/828744287579/scratchpad/cold/work"); os.environ.setdefault("DATABASE_URL", "postgresql://postgres@127.0.0.1:5433/postgres")
import builtins; src = open("/tmp/claude-0/s/828744287579/scratchpad/cold/work/stops.py").read().split("WANTS = os.environ.get")[0]; WANTS = ""; exec(src)
import skribl.storage as storage
from skribl.validation import _iter_media_items
from skribl import replace_post
from skribl.wrapping import set_post_wrap
from skribl.models import SkriblPost
def run(act):
    go = Go(); was = storage.externalise_payload; done = []
    def slow(payload, store, it):
        out = was(payload, store, it)
        if not done: done.append(1); t = threading.Thread(target=act, args=(go,)); t.start(); t.join(20)
        return out
    with app.test_request_context("/", base_url=BASE):
        storage.externalise_payload = slow
        try: r = storage.backfill_media(STORE, lambda: db.session, _iter_media_items, after_id=one("select id - 1 from skribl_posts where public_id = ?", go.sid)[0], dry_run=False); said = {k: r[k] for k in ("scanned", "converted") if k in r}
        except Exception as e: db.session.rollback(); said = type(e).__name__
        finally: storage.externalise_payload = was
    old = app.test_client().get(f"/api/skribls/{go.sid}", base_url=BASE); sid = one("select skribl_id from social_posts where public_id = ?", go.pid)[0]; new = app.test_client().get(f"/api/skribls/{sid}", base_url=BASE)
    return said, "the old address answers", old.status_code, "with her song" if old.status_code == 200 and song(old.get_json()) == url(go.raw) else "", "; the post's own has", {url(go.raw): "the song", url(go.other): "the new song", None: "no song"}.get(song(new.get_json()) if new.status_code == 200 else None), "; wrap", (new.get_json() or {}).get("skribl", {}).get("wrap")
print("nobody else there :", run(lambda g: None)); print("she takes the song out:", run(lambda g: g.none())); print("she puts another in   :", run(lambda g: g.another()))
def wraps(g):
    from namesite import still
    d = g.sung(g.raw)
    with app.test_request_context("/", base_url=BASE): set_post_wrap(g.sid, {"fit": "cover", "at": 25} if False else {"at": 25}, d["thumbnail"], author_id=juno[1]); db.session.commit()
_two = Go.sung
def two(self, r, mark=None): d = drawing(lines=[line(mark or VIOLET, (.1, .9), (.9, .9)), line(VIOLET, (.1, .5), (.9, .5))]); r and d["frames"][0].update(music={"data": url(r), "name": "x", "trimStart": 0, "trimEnd": 2}); return d
Go.sung = two
print("she wraps it again    :", run(wraps)); import namesite; namesite.SRV.shutdown()
