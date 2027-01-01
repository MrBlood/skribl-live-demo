"""A drawing from before v321 (no stripped mark), its song an MP3 that says where it was recorded."""
from lab import *
from skribl import read_payload
def id3(text):
    body = b"\x00" + text
    frame = b"TIT2" + struct.pack(">I", len(body)) + b"\x00\x00" + body
    n = len(frame)
    return b"ID3\x03\x00\x00" + bytes([(n >> 21) & 127, (n >> 14) & 127, (n >> 7) & 127, n & 127]) + frame
mp3 = id3(b"Recorded at 14 Elm Street") + b"\xff\xfb\x90\x00" + random.Random(1).randbytes(20000)
with inside():
    pid = with_song(mp3, "audio/mpeg")
sid = sid_of(pid)
with app.app_context():
    row = db.session.execute(sa.select(SkriblPost).where(SkriblPost.public_id == sid)).scalar_one()
    p = json.loads(json.dumps(row.payload_json)); p.pop("stripped", None)
    from skribl.mediameta import STRIPPED
    p.pop(STRIPPED, None); p["frames"][0]["music"]["data"] = url(mp3, "audio/mpeg")
    row.payload_json = p; db.session.commit()
def says(p):
    return b"Elm Street" in base64.b64decode(p["frames"][0]["music"]["data"].partition(",")[2])
def look(tag):
    with app.app_context():
        got = [says(read_payload(sid, viewer_id=owner[1], inline_media=i)) for i in (False, True)]; db.session.rollback()
    r = Asks(owner).c.get(f"/api/skribls/{sid}?for=wrap", base_url=BASE).get_json()["skribl"]
    print(tag, "| the street is in what is handed on by read_payload (plain, inline_media):", got, "| by the address a player asks:", says(r))
def over_http(tag):
    j = Asks(owner).c.get(f"/p/{pid}/drawback", base_url=BASE).get_json(); print(tag, "| somebody else presses Draw back on it, and the street is in what they are sent:", says(j["payload"]) if "payload" in j else j)
over_http("as it is kept from before"); look("as it is kept from before")
Asks(owner).c.get(f"/api/skribls/{sid}", base_url=BASE)
over_http("after somebody has played it"); look("after somebody has played it")
back = Asks(owner).post("/posts", {"words": "", "draw_back": pid, "payload": drawing(lines=MINE)}); print("a draw-back:", back.get("ok"))
with app.app_context():
    b = read_payload(sid_of(back["post"]), viewer_id=None); print("...and in the draw-back's own song:", says(b))
N.SRV.shutdown()
