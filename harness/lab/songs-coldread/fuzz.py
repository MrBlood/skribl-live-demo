"""strip_payload, as put_away now calls it, over cut and spoilt files of every kind, and over odd JSON: what gets past (ValueError, TypeError, KeyError)?"""
import sys, random, base64, struct, collections, time
sys.dont_write_bytecode = True; sys.path.insert(0, "/tmp/claude-0/s/642407649465/scratchpad/songsin")
from skribl.mediameta import strip_payload
from skribl.validation import _iter_media_items
from skribl.storage import externalise_payload, DatabaseStore, is_data_url
import skribl.storage as st
R = random.Random(7)
def box(k, b): return struct.pack(">I", 8 + len(b)) + k + b
wav = b"RIFF" + struct.pack("<I", 400) + b"WAVEfmt " + struct.pack("<IHHIIHH", 16, 1, 1, 22050, 22050, 1, 8) + b"LIST" + struct.pack("<I", 20) + b"INFOINAM" + b"x" * 12 + b"data" + struct.pack("<I", 300) + R.randbytes(300)
mp3 = b"ID3\x03\x00\x00\x00\x00\x00\x20" + b"TIT2" + R.randbytes(28) + b"\xff\xfb\x90\x00" + R.randbytes(600) + b"TAG" + b"y" * 125
m4a = box(b"ftyp", b"M4A \0\0\0\0") + box(b"moov", box(b"udta", box(b"meta", b"\0\0\0\0" + R.randbytes(40))) + box(b"trak", R.randbytes(50))) + box(b"mdat", R.randbytes(200))
flac = b"fLaC" + b"\x00\x00\x00\x22" + R.randbytes(34) + b"\x84\x00\x00\x28" + R.randbytes(40) + R.randbytes(200)
ogg, webm, aac = b"OggS" + R.randbytes(300), b"\x1a\x45\xdf\xa3" + R.randbytes(300), b"\xff\xf1" + R.randbytes(300)
kinds = {"audio/wav": wav, "audio/mpeg": mp3, "audio/mp4": m4a, "audio/flac": flac, "audio/ogg": ogg, "audio/webm": webm, "audio/aac": aac}
bad = collections.Counter(); n = 0; t0 = time.time(); egs = {}
while time.time() - t0 < 25:
    for k, raw in kinds.items():
        b = bytearray(raw[:R.randrange(0, len(raw) + 1)] if R.random() < .6 else raw)
        for _ in range(R.randrange(0, 6)):
            if b: b[R.randrange(len(b))] = R.randrange(256)
        u = f"data:{k};base64," + base64.b64encode(bytes(b)).decode()
        if R.random() < .1: u = u[:-R.randrange(1, 4)]
        n += 1
        try: strip_payload({"frames": [{"music": {"data": u, "name": "x"}}]})
        except Exception as e: bad[(k, type(e).__name__)] += 1; egs.setdefault((k, type(e).__name__), u[:80])
print(n, "files;", dict(bad) or "nothing got out")
odd = [{"frames": {"a": 1}}, {"frames": [[1, 2]]}, {"frames": [{"music": "data:audio/wav;base64,AAAA"}]}, {"music": {"data": ["data:audio/wav;base64,AAAA"]}}, {"frames": "x"}, {"takes": 5, "frames": [{"music": {"data": "data:audio/wav;base64,UklGRg=="}}]}, {"frames": [{"music": {"data": "data:audio/wav;base64,UklGRg==", "name": 5}, "photo": []}]},
       {"thumbnail": 5, "frames": [{"music": {"data": "data:audio/wav;base64,UklGRg=="}}]}, {"frames": [{"music": {"data": "data:audio/wav;base64,UklGRg=="}, "strokes": None, "baseSnapshot": {}}]}, {"photo": "x", "music": {"data": "data:audio/wav;base64,UklGRg=="}}]
for p in odd:
    try: strip_payload(p); said = "ok"
    except Exception as e: said = type(e).__name__ + ": " + str(e)[:60]
    print("  ", str(p)[:90], "->", said)
