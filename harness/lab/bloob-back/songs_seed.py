"""Older drawings with their songs inside them, on a practice site: songs_seed.py FOLDER TREE HOW_MANY"""
import base64, json, os, random, struct, sys
site, tree, many = sys.argv[1], sys.argv[2], int(sys.argv[3])
e = json.load(open(site + "/site.json"))["env"]; os.environ.update(e); sys.path.insert(0, tree); os.chdir(tree)
import sqlalchemy as sa
from app import app, db
from skribl import create_post
from skribl.models import SkriblPost
store = app.blueprints["skribl"].skribl_media_store; store._kinds = ()
def wav(seed, n):
    pcm = random.Random(seed).randbytes(n)
    return "data:audio/wav;base64," + base64.b64encode(b"RIFF" + struct.pack("<I", 36 + n) + b"WAVEfmt " + struct.pack("<IHHIIHH", 16, 1, 1, 44100, 88200, 2, 16) + b"data" + struct.pack("<I", n) + pcm).decode()
with app.test_request_context("/", base_url="http://localhost"):
    db.create_all()
    try: db.session.execute(sa.text("alter table skribl_post_bloobs add column lines integer")); db.session.commit()
    except Exception: db.session.rollback()
    who = db.session.execute(sa.text("select public_id from social_people limit 1")).scalar()
    songs = [wav(i, 1_500_000 + 180_000 * i) for i in range(5)]
    for i in range(many):
        pts = [{"x": 40 + k * 6, "y": 200 + (k * 7 + i * 13) % 160, "t": k * 16, "color": "#7c5cff", "size": 5, **({"start": True} if not k else {})} for k in range(90)]
        create_post({"version": 2, "playbackMode": "replay", "canvasSize": {"cssWidth": 816, "cssHeight": 612}, "visibility": "unlisted", "frames": [{"strokes": pts, "strokeGroups": [90], "music": {"data": songs[i % 5], "name": "a.wav", "trimStart": 0, "trimEnd": 15}}]}, author_id=who)
        db.session.commit()
    print(db.session.execute(sa.select(sa.func.count()).select_from(SkriblPost).where(SkriblPost.has_audio.is_(True))).scalar(), "with music")
