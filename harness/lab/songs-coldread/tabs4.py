"""The Room card in a browser, with real room in it: one song that can't be read, a table that is busy, the page opened again, and how often the button says there is more to give."""
from lab import *
import logging, psycopg; logging.disable(logging.CRITICAL)
from namesite import See, sync_playwright, PHONE
with inside():
    for i in range(14): with_song(wav(f"w{i % 3}", 2_600_000), words=f"older {i}")
    bad = with_song(wav("odd"))
with app.app_context():
    row = db.session.execute(sa.select(SkriblPost).where(SkriblPost.public_id == sid_of(bad))).scalar_one()
    p = json.loads(json.dumps(row.payload_json)); p["frames"][0]["music"]["data"] = "data:audio/wav;base64,UklGRg"; row.payload_json = p; db.session.commit()
def size(): return round(one("select pg_database_size(current_database())")[0] / 1e6)
with sync_playwright() as pw:
    b = pw.chromium.launch(); s = See(b, owner, **PHONE); s.pg.goto(BASE + "/running")
    said = lambda: s.pg.evaluate("() => ['[data-songs-name]', '[data-songs-meta]', '[data-songs-go]'].map((q) => { const e = document.querySelector(q); return e ? e.textContent.trim() : null; })")
    def press(ms):
        ok = s.pg.evaluate("() => { const g = document.querySelector('[data-songs-go]'); if (g) g.click(); return !!g; }"); s.pg.wait_for_timeout(ms); return ok
    print(size(), "MB", said())
    busy = psycopg.connect(OWN.url); busy.execute("select id from skribl_posts limit 1").fetchone()
    press(9000); print("pressed, the table busy:", size(), "MB", said()); busy.rollback(); busy.close()
    press(5000); print("pressed again, free:", size(), "MB", said())
    press(4000); print("pressed again:", size(), "MB", said())
    s.pg.reload(); print("the page again:", said()); s.close(); b.close()
N.SRV.shutdown()
