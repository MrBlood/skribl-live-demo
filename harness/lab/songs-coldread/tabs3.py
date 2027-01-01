"""The Room card's own page, in a browser: one song that can't be moved, and what its words and its button are then; and a give-back that meets a busy table."""
from lab import *
import logging, psycopg; logging.disable(logging.CRITICAL)
from namesite import See, sync_playwright, PHONE
def planted(change):
    with inside(): pid = with_song(wav("odd"))
    with app.app_context():
        row = db.session.execute(sa.select(SkriblPost).where(SkriblPost.public_id == sid_of(pid))).scalar_one()
        p = json.loads(json.dumps(row.payload_json)); change(p); row.payload_json = p; db.session.commit()
    return pid
with inside():
    for i in range(3): with_song(wav(f"w{i}"))
bad = planted(lambda p: p["frames"][0]["music"].update(data="data:audio/wav;base64,UklGRg"))
with sync_playwright() as pw:
    b = pw.chromium.launch(); s = See(b, owner, **PHONE); s.pg.goto(BASE + "/running")
    said = lambda: s.pg.evaluate("() => ['[data-songs-name]', '[data-songs-meta]', '[data-songs-go]'].map((q) => { const e = document.querySelector(q); return e ? e.textContent : null; })")
    for k in range(2):
        s.pg.evaluate("() => document.querySelector('[data-songs-go]').click()"); s.pg.wait_for_timeout(2500); print("pressed", k + 1, said(), "songs moved in truth:", one("select count(*) from skribl_songs")[0])
    with OWN.connect() as c: c.execute("delete from skribl_posts where public_id = ?", (sid_of(bad),))
    busy = psycopg.connect(OWN.url); busy.execute("select id from skribl_posts limit 1").fetchone()
    s.pg.goto(BASE + "/running"); print("with the malformed one gone:", said()); s.pg.evaluate("() => document.querySelector('[data-songs-go]').click()"); s.pg.wait_for_timeout(6500); print("the table busy as it gives back:", said())
    busy.rollback(); busy.close(); s.pg.reload(); print("the page again, the table free:", said()); s.close(); b.close()
N.SRV.shutdown()
