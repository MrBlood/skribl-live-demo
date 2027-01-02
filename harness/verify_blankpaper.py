"""A drawing is handed over without the picture of blank paper it was begun on (Jan 2, 2027; describing.without_blank_paper).

WHAT IT IS. Until Jan 1 the Pad kept the canvas each take began on (`baseSnapshot`), and it was blank in all but the rarest: 131,000 characters of
nothing in every drawing made on a phone. Whoever watched one fetched it and unpacked it, 18 MB, before its first line could be drawn: on a slow phone
a third of a second, and 54 KB of 59. New drawings carry none (verify_emptytake); what these carry is left out as they are handed over, and what is
kept of them stays as it is.

WHAT IS ASKED
  * Played, and read by a host (read_payload, both its ways): no picture of blank paper, on its page or beside its pages, a phone's and a desk's, however
    the picture was packed; everything else of it as it was, to the letter; and what is kept is not touched.
  * ONE WITH ANYTHING IN IT IS HANDED OVER WITH IT: one dot hardly there, in the last corner; white paper; a picture of another kind, a broken one, one
    that isn't a picture, an address of one.
  * It is looked at once, whoever asks and however often, and never further than the first thing in it, nor past the size it says; not at all where that
    is more than a picture may be. What has been looked at is remembered of five hundred and no more.

In-process, no server, no browser.
"""
import base64
import copy
import json
import os
import random
import struct
import sys
import tempfile
import zlib
from pathlib import Path

from assertions import make_check
import owndb

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
results = []
check = make_check(results, with_detail=True)
OWN = owndb.fresh(os.path.join(tempfile.mkdtemp(prefix="skribl-blank-"), "blank.db"))
os.environ.update(DATABASE_URL=OWN.url, SECRET_KEY="harness-blankpaper", SKRIBL_RATE_MAX_POSTS="100000", SKRIBL_RATE_MAX_ATTEMPTS="100000")

from app import app, db                                # noqa: E402
import skribl.describing as describing                 # noqa: E402
from skribl import read_payload                        # noqa: E402
from skribl.models import SkriblPost, session          # noqa: E402
from skribl.validation import MAX_IMAGE_PIXELS         # noqa: E402

with app.app_context():
    db.create_all()
client = app.test_client()
RND = random.Random(2)


def png(wide, high, rows=None, *, kind=6, deep=8, laced=0, level=6, piece=8192):
    """A PNG of these rows (each with its filter in front), every row clear where none are given; in pieces, as a browser writes one."""
    part = lambda name, b: struct.pack(">I", len(b)) + name + b + struct.pack(">I", zlib.crc32(name + b))      # noqa: E731
    rows = rows if rows is not None else b"".join(bytes([RND.choice([0, 1, 2, 3, 4])]) + bytes(wide * 4) for _ in range(high))
    z = zlib.compress(rows, level)
    return b"\x89PNG\r\n\x1a\n" + part(b"IHDR", struct.pack(">IIBBBBB", wide, high, deep, kind, 0, 0, laced)) + b"".join(part(b"IDAT", z[i:i + piece]) for i in range(0, len(z), piece)) + part(b"IEND", b"")


url = lambda raw, kind="image/png": f"data:{kind};base64," + base64.b64encode(raw).decode()      # noqa: E731
LINES = [{"x": 10 + i, "y": 20 + i % 5, "t": i * 12, "color": "#7c5cff", "size": 6, **({"start": True} if not i else {})} for i in range(40)]


def drawing(page=None, beside=None, pages=1):
    """A drawing of some pages, with a picture it was begun on in its first page, or beside them."""
    frames = [{"strokes": copy.deepcopy(LINES), "strokeGroups": [40], **({"baseSnapshot": page} if page is not None and not n else {})} for n in range(pages)]
    return {"frames": frames, **({"baseSnapshot": beside} if beside is not None else {}), "background": {"color": "#f6f2ea"}, "canvasSize": {"cssWidth": 402, "cssHeight": 715},
            "playbackMode": "replay", "version": 2, "schemaVersion": 2}


def put(payload):
    """A row as one kept it, whatever a post may say today."""
    pid = "blank" + "".join(RND.choice("abcdefghijkmnpqrstuvwxyz") for _ in range(7))
    with app.test_request_context("/"):
        session().add(SkriblPost(public_id=pid, title="From before", payload_json=payload, has_audio=False, delete_token_hash="x" * 64, visibility="public"))
        session().commit()
    return pid


def handed(pid):
    """(as it is played, as a host reads it, as a host reads it with its picture and music as data), and what is kept."""
    r = client.get(f"/api/skribls/{pid}")
    with app.test_request_context("/"):
        return [r.get_json()["skribl"], read_payload(pid), read_payload(pid, inline_media=True)], session().query(SkriblPost).filter_by(public_id=pid).one().payload_json


bases = lambda p: [p.get("baseSnapshot")] + [f.get("baseSnapshot") for f in p["frames"]]      # noqa: E731
bare = lambda p: {**{k: v for k, v in p.items() if k not in ("baseSnapshot", "title", "caption", "metadataStripped")},      # noqa: E731
                  "frames": [{k: v for k, v in f.items() if k != "baseSnapshot"} for f in p["frames"]]}

print("AS IT IS HANDED OVER")
phone, desk, packed = url(png(1593, 2832)), url(png(816, 612)), url(png(402, 715, level=0, piece=70_000))
said = {}
for name, was in (("on its page, a phone's", drawing(phone)), ("beside its pages, a desk's", drawing(None, desk, 3)), ("in both, packed otherwise", drawing(packed, packed, 2))):
    hand, kept = handed(put(was))
    said[name] = [[bases(p) == [None] * (len(p["frames"]) + 1) for p in hand], [bare(p) == bare(was) for p in hand], kept == was]
given = drawing(desk, desk, 2)      # (a row's own drawing, which whatever is written back of that row would write with it)
was = copy.deepcopy(given)
describing.without_blank_paper(given)
check("played, and read by a host both ways, it comes with no picture of blank paper, a phone's or a desk's, however it was packed, on its page or beside its pages; all else of it is as it was; and what is kept, and what was handed in, is not touched",
      all(v == [[True] * 3, [True] * 3, True] for v in said.values()) and given == was, json.dumps([said, given == was]))

print("WHAT HAS ANYTHING IN IT")
clear = b"".join(b"\0" + bytes(60 * 4) for _ in range(80))
dot = bytearray(clear)
dot[-1] = 1
first = bytearray(clear)
first[4] = 1
something = {"a dot hardly there, in the last corner": png(60, 80, bytes(dot)), "a dot hardly there, in the first": png(60, 80, bytes(first)),
             "white paper": png(60, 80, b"".join(b"\0" + b"\xff" * 240 for _ in range(80))), "a picture with no clear in it": png(60, 80, b"".join(b"\0" + bytes(180) for _ in range(80)), kind=2),
             "one of sixteen bits": png(60, 80, b"".join(b"\0" + bytes(480) for _ in range(80)), deep=16), "one in two passes": png(60, 80, clear, laced=1),
             "one cut short": png(60, 80, clear)[:60], "one a row short": png(60, 80, clear[:-241]), "one whose dots can't be unpacked": png(60, 80).replace(b"IDAT\x78", b"IDAT\x00")}
odd = {**{k: url(v) for k, v in something.items()}, "a JPEG": url(b"\xff\xd8\xff" + bytes(60), "image/jpeg"), "letters that are no picture": "data:image/png;base64,abcde", "nothing after the comma": "data:image/png;base64,",
       "an address": "/media/" + "a" * 64 + ".png", "an empty one": ""}
said = {}
for name, pic in odd.items():
    hand, kept = handed(put(drawing(pic)))
    said[name] = [[p["frames"][0].get("baseSnapshot") == pic for p in hand], kept == drawing(pic)]
check("one with anything in it, one of another kind, one that can't be read and one that is an address are handed over as they were, with everything else", all(v == [[True] * 3, True] for v in said.values()),
      json.dumps({k: v for k, v in said.items() if v != [[True] * 3, True]}))

print("WHAT LOOKING AT ONE COSTS")
was, looked = describing._clear_png, []
describing._clear_png = lambda raw: looked.append(len(raw)) or was(raw)
try:
    describing._BLANK.clear()
    a, b = put(drawing(phone)), put(drawing(None, phone))
    for _ in range(3):
        handed(a), handed(b)
    once = len(looked)
    for n in range(620):
        describing.without_blank_paper(drawing(url(png(2, 2, None) + bytes([n % 251, n // 251]))))
    kept_ = len(describing._BLANK)
finally:
    describing._clear_png = was


class Counts:
    """zlib's unpacking, and how much was asked of it."""
    def __init__(self):
        self.out, self.real = 0, zlib.decompressobj

    def decompressobj(self):
        mine, real = self, self.real()

        class One:
            @property
            def unconsumed_tail(self):
                return real.unconsumed_tail

            def decompress(self, b, most=0):
                got = real.decompress(b, most)
                mine.out += len(got)
                return got
        return One()
    error = zlib.error


def unpacked(raw):
    counts, was_ = Counts(), describing.zlib
    describing.zlib = counts
    try:
        return describing._clear_png(raw), counts.out
    finally:
        describing.zlib = was_


more = unpacked(png(60, 80, clear + bytes(40_000_000)))      # (says 60 by 80, and goes on for forty megabytes)
early = unpacked(png(1000, 4000, b"\0" + b"\1" * 4000 + bytes(4001 * 3999)))
huge = unpacked(png(MAX_IMAGE_PIXELS // 1000 + 1, 1000, b"\0" * 1000))
check("it is looked at once, whoever asks and however often; no further than the first thing in it, nor past the size it says it is; not at all where that is more than a picture may be; and no more than five hundred are remembered",
      once == 1 and kept_ <= 500 and more[0] is True and more[1] < 600_000 and early[0] is False and early[1] < 600_000 and huge == (False, 0), json.dumps([once, kept_, more, early, huge]))

print("\n" + "=" * 62)
ok = sum(1 for r in results if r[0])
print(f"{ok}/{len(results)} passed" + ("" if ok == len(results) else "  FAILURES: " + "; ".join(r[1] for r in results if not r[0])))
sys.exit(0 if ok == len(results) else 1)
