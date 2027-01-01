"""How much "Empty" the Room card sees in a table that has just been written anew, by how large the drawings are: does the button that gives room back ever go away?"""
from lab import *
import logging; logging.disable(logging.CRITICAL)
from skribl import room_taken, give_room_back
import social.running as running
N_, KB, KIND = int(os.environ.get("MANY", "150")), int(os.environ.get("KB", "900")), os.environ.get("WHAT", "points")
with app.app_context():
    one_ = with_song(wav("x", 2000)); row = db.session.execute(sa.select(SkriblPost)).scalars().first(); cols = {c.name: getattr(row, c.key) for c in SkriblPost.__table__.columns if c.name not in ("id", "public_id")}
    rnd = random.Random(1)
    for i in range(N_):
        if KIND == "photo": body = {"frames": [{"strokes": [], "photo": {"data": "data:image/jpeg;base64," + base64.b64encode(rnd.randbytes(KB * 750)).decode()}}]}
        else: body = {"frames": [{"strokes": [{"x": round(rnd.uniform(0, 800), 2), "y": round(rnd.uniform(0, 600), 2), "t": k * 16, "color": "#7c5cff", "size": round(rnd.uniform(2, 9), 2)} for k in range(KB * 14)]}]}
        db.session.execute(SkriblPost.__table__.insert().values(**dict(cols, payload_json=body, public_id=f"er{i}", has_audio=False))); db.session.commit()
    def look(tag):
        t = {p["what"]: p["bytes"] for p in room_taken()}; db.session.commit()
        print(f"  {tag}: drawings {t.get('drawings', 0) / 1e6:.1f} MB, empty {t.get('empty', 0) / 1e6:.1f} MB ->", "THE BUTTON" if running.spare([{"what": "empty", "bytes": t.get("empty", 0)}]) else "no button")
    print(KIND, N_, "drawings of about", KB, "KB"); look("as made"); print("  given back:", give_room_back()); look("just written anew")
N.SRV.shutdown()
