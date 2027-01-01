"""One song under three drawings on a database of its own: how many times is it kept? And what does a player wait for?"""
import base64, json, os, sys, tempfile, struct, random
d = tempfile.mkdtemp(); os.environ["DATABASE_URL"] = f"sqlite:///{d}/t.db"; os.environ["SECRET_KEY"] = "x"; os.environ["SKRIBL_RATE_MAX_POSTS"] = "1000"
sys.path.insert(0, "/home/user/skribl-live-demo"); sys.path.insert(0, "/home/user/skribl-live-demo/harness")
import app as A
app = A.app
random.seed(4); pcm = bytes(random.getrandbits(8) for _ in range(300_000))
wav = b"RIFF" + struct.pack("<I", 36 + len(pcm)) + b"WAVEfmt " + struct.pack("<IHHIIHH", 16, 1, 1, 22050, 22050, 1, 8) + b"data" + struct.pack("<I", len(pcm)) + pcm
song = "data:audio/wav;base64," + base64.b64encode(wav).decode()
import skribl
from skribl.models import SkriblPost, session
with app.app_context():
    try: skribl.create_all(A.db.engine)
    except Exception as e: print("create_all", e)
    import social.models as M
    [b.metadata.create_all(A.db.engine) for b in {getattr(M, n) for n in dir(M) if hasattr(getattr(M, n), 'metadata') and hasattr(getattr(M, n).metadata, 'create_all')}]
    from skribl import create_post
    ids = []
    for i in range(3):
        pts = [{"x": 10 + k, "y": 10 + k * i, "t": k * 16, "color": "#1a1530", "size": 4, **({"start": True} if not k else {})} for k in range(40)]
        made = create_post({"version": 2, "playbackMode": "replay", "canvasSize": {"cssWidth": 816, "cssHeight": 612}, "visibility": "unlisted",
                            "frames": [{"strokes": pts, "strokeGroups": [40], "music": {"data": song, "name": "a.wav"}}]}, author_id="1")
        ids.append(made.public_id)
    session().commit()
    print("the song, as it was handed:", len(song), " kept, each row:", [len(json.dumps(p.payload_json)) for p in session().query(SkriblPost).all()])
    c = app.test_client(); r = c.get(f"/api/skribls/{ids[0]}"); print("what a player asks for:", r.status_code, len(r.data), "bytes; the song is in it:", song[:60].encode() in r.data)
