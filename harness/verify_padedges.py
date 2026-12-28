"""The Pad's edges a read-only review found before the next seal (after v326).

Seven paths a person can walk that left the Pad in a state it should not be
in. Each section is driven through the real page with real input where input
is the point, and each was red on the code before its fix:

  * the photo and the music outlive Clear drawing and a post: their bytes
    were deleted while they stayed on screen, so a reload said "Media
    missing" under a pill that had said Saved;
  * Undo and Redo during a replay end it first: the keyboard reached them
    and the canvas jumped while the replay painted on, and a one-stroke
    drawing lost Play/Stop with the replay still running;
  * a shape tap with no drag draws nothing and starts no take, where it
    started an empty one and the next drawing was never recorded;
  * a reload keeps the drawing's name, its pauses and its viewers' speed;
  * New Skribl clears a photo on its own, where it said "Already a fresh one";
  * an image export taken mid-replay is the whole drawing, not the replay so far;
  * a draft opened over a drawing never played paints its see-through strokes
    once, where the old drawing's base decode painted them a second time.

And an eighth, from the developer audit of Dec 24 (its first and tenth):

  * a file is asked what it is before the drawing makes way for it: a file
    that is no drawing's is refused whatever marker it carries, two pages
    that do not say what they are are a flip's, a take still recording is
    left be, a drawing's file still opens, and a load that stops after the
    canvas was cleared lays the drawing that was there back.

And the audit's second: lines all undone are still there to Redo after a
reload.

And a ninth (the audit's fourteenth):

  * a save that was refused is not called kept: after a file is opened with
    the storage refusing every write, the Pad knows nothing of it is kept and
    the way to Flip asks before leaving; once a write takes, it is kept again.
"""
import base64
import json
import os
import struct
import sys
import tempfile
import zlib

BASE = os.environ.get("SKRIBL_BASE", "http://127.0.0.1:5001")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from assertions import make_check  # noqa: E402

try:
    from playwright.sync_api import sync_playwright
except Exception as exc:                                   # pragma: no cover
    print(f"SUITE-SKIPPED: playwright unavailable ({exc})")
    raise SystemExit(77)

results = []
check = make_check(results)
DESK = dict(viewport={"width": 1280, "height": 900})


def png(w, h):
    """A real PNG, so the photo path's validators see a real image."""
    raw = b"".join(b"\x00" + bytes((40, 160, 90)) * w for _ in range(h))
    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))


PHOTO = os.path.join(tempfile.gettempdir(), "padedges-photo.png")
with open(PHOTO, "wb") as fh:
    fh.write(png(64, 48))
with open(PHOTO, "rb") as fh:   # ...and as a file that carries its own photo holds it
    PHOTO_URL = "data:image/png;base64," + base64.b64encode(fh.read()).decode()

INKED = """() => { const d = ctx.getImageData(0, 0, canvas.width, canvas.height).data;
  let n = 0; for (let i = 3; i < d.length; i += 4) if (d[i]) n++; return n; }"""
PHOTO_ON = "() => !!(photoBgImg && photoBgImg.style.display !== 'none' && photoBgImg._fileName)"
# The bytes under the key the Pad holds for that kind: each file has one of its own (verify_ownbytes).
STORE_HAS = ("(k) => { const id = (typeof _mediaId !== 'undefined' && _mediaId[k.split(':')[1]]) || null;"
             " return window.SkriblDraftStore.get(id ? k + ':' + id : k).then(r => !!(r && r.blob), () => 'error'); }")


def page_on(b, path="/skribl-pad"):
    ctx = b.new_context(**DESK)
    pg = ctx.new_page()
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(BASE + path, wait_until="load")
    pg.evaluate("() => localStorage.clear()")
    pg.reload(wait_until="load")
    pg.wait_for_function("() => typeof strokeGroups !== 'undefined' && !!window.SkriblDraftStore", timeout=15000)
    pg.evaluate("() => window.SkriblHints && window.SkriblHints.hide()")
    return ctx, pg, errs


def stroke(pg, pts, steps=8):
    box = pg.locator("#canvas").bounding_box()
    pg.mouse.move(box["x"] + pts[0][0], box["y"] + pts[0][1])
    pg.mouse.down()
    for x, y in pts[1:]:
        pg.mouse.move(box["x"] + x, box["y"] + y, steps=steps)
    pg.mouse.up()


def add_photo(pg):
    pg.set_input_files("#photoInput", PHOTO)
    pg.wait_for_function(PHOTO_ON, timeout=8000)
    # Asked again until it is so, each answer awaited: a wait_for_function whose question answers with a promise
    # takes the promise for its yes, and this one had gone by at once since it was written (Dec 24).
    for _ in range(80):
        if pg.evaluate(STORE_HAS, "pad:photo") is True:
            break
        pg.wait_for_timeout(100)
    pg.evaluate("() => openDrawer(null)")
    pg.wait_for_timeout(200)


with sync_playwright() as sp:
    b = sp.chromium.launch()

    print("\nPAD — the photo and the music outlive Clear drawing and a post")
    ctx, pg, errs = page_on(b)
    add_photo(pg)
    stroke(pg, [(100, 100), (240, 160), (360, 120)])
    pg.click("#recordBtn")                       # Done
    pg.wait_for_timeout(300)
    pg.evaluate("() => { openDrawer('draw'); const c = document.getElementById('clearDrawerBtn'); c.click(); c.click(); openDrawer(null); }")
    pg.wait_for_timeout(2200)                    # the autosave's 1.2 s, and the write
    kept = pg.evaluate(STORE_HAS, "pad:photo")
    # The drawing went, the photo stayed, and the autosave says so on its own,
    # not only when a page hide flushes it (dropping it lost the photo to a
    # browser that closed without one).
    slot = pg.evaluate("() => { const r = localStorage.getItem('skribl_autosave_v1'); return r ? JSON.parse(r) : null; }")
    check("Clear drawing rewrites the autosave with the photo in it, and keeps the photo's bytes",
          kept is True and bool(slot) and bool((slot or {}).get("photoMeta")) and not (slot or {}).get("strokes"),
          f"bytes {kept}; autosave {('photoMeta ' + str(bool(slot.get('photoMeta'))) + ', strokes ' + str(len(slot.get('strokes') or []))) if slot else None}")
    pg.reload(wait_until="load")
    pg.wait_for_function("() => typeof strokeGroups !== 'undefined'", timeout=15000)
    pg.wait_for_timeout(2500)
    cleared = pg.evaluate("() => ({ photo: (" + PHOTO_ON + ")(), strokes: strokes.length })")
    check("...and a reload straight after brings back the photo alone",
          cleared["photo"] and cleared["strokes"] == 0, f"after the reload {cleared}")
    stroke(pg, [(120, 300), (260, 330), (400, 290)])
    pg.wait_for_timeout(2200)                    # the autosave's 1.2 s, and the write
    pg.reload(wait_until="load")
    pg.wait_for_function("() => typeof strokeGroups !== 'undefined'", timeout=15000)
    pg.wait_for_timeout(2500)                    # the photo comes back from the store
    back = pg.evaluate("""() => ({ photo: !!(photoBgImg && photoBgImg.style.display !== 'none' && photoBgImg._fileName),
        strokes: strokes.length, missing: !!document.querySelector('.media-missing:not([hidden]), #mediaMissing:not([hidden])') })""")
    check("...and the next drawing over it comes back with it after another reload",
          back["photo"] and back["strokes"] > 0, f"after the reload {back}")
    # The post path drops the draft (it was posted) while the photo stays on the
    # page; the property is the store, so it is read straight after the drop.
    pg.evaluate("() => clearAutosave()")
    pg.wait_for_timeout(300)
    check("...and dropping the draft after a post keeps the bytes while the photo is on the page",
          pg.evaluate(STORE_HAS, "pad:photo") is True and pg.evaluate(PHOTO_ON),
          f"store {pg.evaluate(STORE_HAS, 'pad:photo')}, photo on page {pg.evaluate(PHOTO_ON)}")
    check("no page errors around the photo", not errs, "; ".join(errs[:2]))
    ctx.close()

    print("\nPAD — Undo and Redo during a replay end it first")
    ctx, pg, errs = page_on(b)
    for k in range(3):
        stroke(pg, [(80 + 120 * k, 100), (120 + 120 * k, 300), (160 + 120 * k, 120)], steps=25)
        pg.wait_for_timeout(300)
    pg.click("#recordBtn")
    pg.wait_for_timeout(300)
    pg.click("#playBtn")
    pg.wait_for_timeout(250)
    pg.keyboard.press("Control+z")
    pg.wait_for_timeout(120)
    u = pg.evaluate("() => ({ playing, groups: strokeGroups.length, replaying: document.body.classList.contains('replaying') })")
    pg.keyboard.press("Control+Shift+z")
    pg.wait_for_timeout(120)
    r = pg.evaluate("() => ({ playing, groups: strokeGroups.length })")
    check("Ctrl+Z mid-replay ends the replay, then undoes one stroke; Redo brings it back",
          u["playing"] is False and not u["replaying"] and u["groups"] == 2 and r["groups"] == 3,
          f"after Ctrl+Z {u}; after redo {r}")
    ctx.close()
    ctx, pg, errs = page_on(b)
    stroke(pg, [(80, 100), (300, 300), (500, 120)], steps=60)
    pg.click("#recordBtn")
    pg.wait_for_timeout(300)
    pg.click("#playBtn")
    pg.wait_for_timeout(150)
    pg.keyboard.press("Control+z")
    pg.wait_for_timeout(2500)                    # long past the replay's end
    one = pg.evaluate("() => ({ playing, strokes: strokes.length })")
    one["inked"] = pg.evaluate(INKED)
    check("...and undoing a one-stroke drawing mid-replay leaves a blank canvas and no replay",
          one["playing"] is False and one["strokes"] == 0 and one["inked"] == 0, str(one))
    check("no page errors from Undo during a replay", not errs, "; ".join(errs[:2]))
    ctx.close()

    print("\nPAD — a shape tap with no drag draws nothing and starts no take")
    for kind in ("ellipse", "poly"):
        ctx, pg, errs = page_on(b)
        pg.click("#shapeToolBtn")
        pg.wait_for_timeout(150)
        pg.click(f'#shapeSeg [data-shape="{kind}"]')
        pg.wait_for_timeout(150)
        pg.evaluate("() => { document.getElementById('shapePop').hidden = true; }")
        box = pg.locator("#canvas").bounding_box()
        pg.mouse.click(box["x"] + 200, box["y"] + 200)
        pg.wait_for_timeout(200)
        tap = pg.evaluate("() => ({ recording, hasContent, undo: undoStack.length })")
        pg.click("#penToolBtn")
        pg.wait_for_timeout(100)
        stroke(pg, [(100, 300), (250, 320), (400, 280)])
        pg.click("#recordBtn")                   # Done
        pg.wait_for_timeout(300)
        after = pg.evaluate("() => ({ strokes: strokes.length, recorded, post: !document.getElementById('postBtn').disabled })")
        check(f"{kind}: a tap with no drag starts no take and marks nothing drawn; the next pen stroke records",
              tap["recording"] is False and tap["hasContent"] is False and tap["undo"] == 0
              and after["strokes"] > 0 and after["recorded"] and after["post"],
              f"after the tap {tap}; after a pen stroke and Done {after}")
        check(f"{kind}: no page errors", not errs, "; ".join(errs[:2]))
        ctx.close()

    print("\nPAD — a reload keeps the name, the pauses and the viewers' speed")
    ctx, pg, errs = page_on(b)
    pg.evaluate("""() => { const n = document.getElementById('skriblName'); n.value = 'Lighthouse';
        n.dispatchEvent(new Event('input')); setPauseMode('keep'); authorSpeed = 2; }""")
    stroke(pg, [(100, 100), (200, 160), (320, 120)])
    pg.wait_for_timeout(2200)
    pg.reload(wait_until="load")
    pg.wait_for_function("() => typeof strokeGroups !== 'undefined'", timeout=15000)
    pg.wait_for_timeout(1500)
    kept = pg.evaluate("""() => ({ strokes: strokes.length, name: document.getElementById('skriblName').value,
        pause: pauseMode, speed: authorSpeed })""")
    check("the name, Keep pauses and a 2x start for viewers come back after a reload",
          kept["strokes"] > 0 and kept["name"] == "Lighthouse" and kept["pause"] == "keep" and kept["speed"] == 2,
          str(kept))
    ctx.close()

    print("\nPAD — New Skribl clears a photo on its own")
    ctx, pg, errs = page_on(b)
    add_photo(pg)
    pg.click("#menuBtn")
    pg.wait_for_timeout(400)
    pg.click("#menuNewTile")
    pg.wait_for_timeout(400)
    pg.click("#clearMenuItem")
    pg.wait_for_timeout(600)
    gone = pg.evaluate(PHOTO_ON)
    toast = pg.evaluate("() => { const t = document.getElementById('toast'); return t && !t.hidden ? t.textContent : ''; }")
    check("New Skribl with only a photo takes the photo away, and offers Undo",
          gone is False and "New Skribl" in toast, f"photo still on: {gone}; toast {toast!r}")
    ctx.close()

    print("\nPAD — an image export taken mid-replay is the whole drawing")
    ctx, pg, errs = page_on(b)
    for k in range(3):
        stroke(pg, [(80 + 120 * k, 100), (120 + 120 * k, 300), (160 + 120 * k, 120)], steps=25)
        pg.wait_for_timeout(300)
    pg.click("#recordBtn")
    pg.wait_for_timeout(300)
    full = pg.evaluate(INKED)
    pg.click("#playBtn")
    pg.wait_for_timeout(300)
    box = pg.locator("#canvas").bounding_box()
    pg.mouse.click(box["x"] + 600, box["y"] + 500)   # tap to pause, part-way
    pg.wait_for_timeout(200)
    part = pg.evaluate(INKED)
    pg.click("#menuBtn")
    pg.wait_for_timeout(400)
    pg.click("#exportItem")
    pg.wait_for_timeout(500)
    shown = pg.evaluate("() => ({ playing, inked: (" + INKED + ")() })")
    check("opening Export mid-replay ends the replay and shows the whole drawing to save",
          part < full and shown["playing"] is False and shown["inked"] == full,
          f"whole {full}, paused at {part}, at Export {shown}")
    ctx.close()

    print("\nPAD — a draft opened over a drawing never played paints its strokes once")
    # (In the bitmap's own pixels, whatever size the paper is shown at: it is a little over the drawing's own at this window since it has the tabs' room.)
    ALPHA = "([x, y]) => { const d = ctx.canvas.width / authoredW; return ctx.getImageData(Math.round(x * d), Math.round(y * d), 1, 1).data[3]; }"
    ctx, pg, errs = page_on(b)
    pg.evaluate("() => { const s = document.getElementById('opacitySlider'); s.value = 50; s.dispatchEvent(new Event('input')); }")
    stroke(pg, [(100, 200), (400, 200)], steps=30)
    pg.click("#recordBtn")
    pg.wait_for_timeout(300)
    snap = pg.evaluate("() => JSON.stringify(serializeSkribl())")
    pt = pg.evaluate("() => [strokes[Math.floor(strokes.length / 2)].x, strokes[Math.floor(strokes.length / 2)].y]")
    ref = pg.evaluate(ALPHA, pt)
    ctx.close()
    ctx, pg, errs = page_on(b)
    stroke(pg, [(100, 400), (400, 420)], steps=20)
    pg.click("#recordBtn")
    pg.wait_for_timeout(300)
    pg.evaluate("(s) => loadSkribl(JSON.parse(s))", snap)
    pg.wait_for_timeout(900)
    got = pg.evaluate(ALPHA, pt)
    check("a 50% stroke reads the same alpha opened over another drawing as drawn alone",
          ref > 0 and abs(got - ref) <= 4, f"alone {ref}, opened over a drawing never played {got}")
    check("no page errors opening a draft", not errs, "; ".join(errs[:2]))
    ctx.close()

    # THE DEVELOPER AUDIT OF DEC 24, its first and tenth, tried here the same day: a line drawn and kept, then Open a
    # file on {"name":"settings","version":1}, and the Pad said "Opened your file" over an empty canvas, its kept copy
    # gone. lib/savedrafts.js fileKind; editor_draft.js, the picker.
    print("\nPAD — a file is asked what it is before the drawing makes way for it")
    files = tempfile.mkdtemp(prefix="padedges-files-")

    def as_file(name, doc):
        path = os.path.join(files, name)
        with open(path, "w", encoding="utf-8") as f:
            f.write(doc if isinstance(doc, str) else json.dumps(doc))
        return path

    STATE = """() => { let kept = null; try { const r = JSON.parse(localStorage.getItem('skribl_autosave_v1') || 'null');
        kept = r ? (Array.isArray(r.strokes) ? r.strokes.length : 'no points') : null; } catch (e) { kept = 'unreadable'; }
      const t = document.getElementById('toast');
      return { points: strokes.length, lines: strokeGroups.length, name: window.SkriblName ? window.SkriblName.get() : null,
               said: t && !t.hidden ? t.textContent.trim() : '', kept: kept, taking: typeof recording !== 'undefined' && !!recording,
               undo: !document.getElementById('undoBtn').disabled }; }"""

    def open_file(pg, path, wait=900):
        pg.set_input_files("#draftInput", path)
        pg.wait_for_timeout(wait)
        return pg.evaluate(STATE)

    def drawn(done=True):
        ctx, pg, errs = page_on(b)
        stroke(pg, [(100, 200), (400, 220)], steps=12)
        if done:
            pg.click("#recordBtn")
        pg.evaluate("() => window.SkriblName && window.SkriblName.set('The one I am keeping')")
        pg.wait_for_function("() => { try { const r = JSON.parse(localStorage.getItem('skribl_autosave_v1')); return !!r && r.strokes.length > 0 && r.title === 'The one I am keeping'; } catch (e) { return false; } }", timeout=10000)
        pg.wait_for_timeout(300)
        return ctx, pg, errs

    ctx, pg, errs = drawn()
    another = pg.evaluate("() => { const d = serializeSkribl(); d.title = 'Another drawing'; for (const p of d.frames[0].strokes) p.y += 150; return d; }")
    first_kind = pg.evaluate("() => { const d = serializeSkribl(), f = d.frames[0]; return { version: 1, title: 'From the first Pad', canvasSize: d.canvasSize, strokes: f.strokes, strokeGroups: f.strokeGroups, background: f.background }; }")
    was = pg.evaluate(STATE)
    NOT_A_DRAFT = "That file isn't a valid draft"
    refused = {}
    for name, doc in (("says version 1 and nothing else", {"name": "settings", "version": 1}),
                      ("a list called frames that holds no page", {"frames": [{"color": "red", "delay": 100}], "title": "Unrelated data", "version": 2}),
                      ("a list of pages where one is no page", {"schemaVersion": 2, "playbackMode": "replay", "frames": [another["frames"][0], "a page"]}),
                      ("a hole where one point of a line should be", dict(another, frames=[dict(another["frames"][0],
                          strokes=another["frames"][0]["strokes"][:2] + [None] + another["frames"][0]["strokes"][3:])])),
                      ("the first Pad's kind of file with a hole in a line", dict(first_kind, strokes=[None] + first_kind["strokes"][1:])),
                      ("a list at the top", [1, 2, 3])):
        got = open_file(pg, as_file("not-a-drawing.json", doc))
        refused[name] = {"said": got["said"], "as it was": {k: got[k] for k in was if k != "said"} == {k: was[k] for k in was if k != "said"}}
    check("a file that is no drawing's is refused, whatever marker it carries (a version and nothing else; a list called frames"
          " that holds no page; one page among them that is none; a hole where a point of a line should be; a list): \""
          + NOT_A_DRAFT + "\", and the drawing, its name, its Undo and its kept copy are as they were",
          was["points"] > 5 and was["kept"] == was["points"] and was["undo"]
          and all(r["said"] == NOT_A_DRAFT and r["as it was"] for r in refused.values()), json.dumps({"before": was, "each": refused}))
    two_pages = {"schemaVersion": 2, "fps": 12, "canvasSize": another["canvasSize"], "frames": [another["frames"][0], another["frames"][0]]}
    flips = {}
    for name, doc in (("two pages that do not say", two_pages), ("two pages that call themselves a drawing", dict(two_pages, playbackMode="replay"))):
        got = open_file(pg, as_file("two-pages.skribl", doc))
        flips[name] = {"said": got["said"], "as it was": {k: got[k] for k in was if k != "said"} == {k: was[k] for k in was if k != "said"}}
    check("more than one page is a flip's, whatever the file says: refused with directions to Flip (the Pad opened two pages"
          " as the first alone, saying Opened your file), nothing changed",
          all("open it in Flip" in v["said"] and v["as it was"] for v in flips.values()), json.dumps(flips))
    pg.reload(wait_until="load")
    pg.wait_for_function("() => typeof strokeGroups !== 'undefined' && strokes.length > 0", timeout=15000)
    back = pg.evaluate(STATE)
    check("...and a reload after all six brings the drawing back, by its name",
          back["points"] == was["points"] and back["name"] == "The one I am keeping", json.dumps(back))

    # ...AND WHAT IS A DRAWING'S STILL OPENS: this Pad's own file, the Pad's first kind (the drawing at the top, no
    # pages), one page that does not say, and a drawing with nothing drawn in it.
    opened = {}
    for name, doc, want in (("this Pad's own file", another, len(another["frames"][0]["strokes"])),
                            ("the Pad's first kind of file", first_kind, len(first_kind["strokes"])),
                            ("one page that does not say", {k: v for k, v in another.items() if k != "playbackMode"}, len(another["frames"][0]["strokes"])),
                            ("a drawing with nothing drawn", dict(another, frames=[dict(another["frames"][0], strokes=[], strokeGroups=[])]), 0),
                            # NEVER A REAL FILE REFUSED: a first-kind file of a photo with no line over it has no list
                            # of points at all (the Pad's own reader takes one for none), and it is a drawing's.
                            ("the first kind, a photo and no lines", {"version": 1, "canvasSize": another["canvasSize"],
                                                                      "photo": {"data": PHOTO_URL, "name": "a-photo.png"}}, 0)):
        got = open_file(pg, as_file("a-drawing.skribl", doc))
        opened[name] = [got["said"], got["points"], got["points"] == want]
    photo_in = pg.evaluate(PHOTO_ON)
    check("a drawing's file still opens: this Pad's own, the Pad's first kind (the drawing at the top), one page that does"
          " not say, a drawing with nothing drawn in it, and the first kind with a photo and no lines (its photo on)",
          all(v[0] == "Opened your file" and v[2] for v in opened.values()) and photo_in, json.dumps(dict(opened, photo=photo_in)))
    check("no page errors through the files", not errs, "; ".join(errs[:2]))
    ctx.close()

    # WORDS TYPED FOR A POST (the audit's twelfth): a title and a caption written for one drawing sat on the Post
    # sheet of the file opened over it, and were kept with that file's drawing.
    WORDS = """() => ({ title: document.getElementById('postTitleInput').value, caption: document.getElementById('postCaptionInput').value,
                        kept: (() => { try { return (serializeAutosave().post) || null; } catch (e) { return 'unreadable'; } })() })"""
    ctx, pg, errs = drawn()
    pg.evaluate("""() => { for (const [id, s] of [['postCaptionInput', 'Notes for the first drawing only'], ['postTitleInput', 'The first drawing']]) {
        const t = document.getElementById(id); t.value = s; t.dispatchEvent(new Event('input', { bubbles: true })); } }""")
    typed = pg.evaluate(WORDS)
    open_file(pg, as_file("not-a-drawing.json", {"name": "settings", "version": 1}))
    kept_on = pg.evaluate(WORDS)
    open_file(pg, as_file("a-drawing.skribl", another))
    after = pg.evaluate(WORDS)
    check("words typed for a post are the drawing's they were typed for: a file refused leaves them on the sheet; a file"
          " opened over the drawing does not take them (the sheet empty, none kept with the new drawing)",
          typed["caption"] == "Notes for the first drawing only" and typed["kept"] and kept_on["caption"] == typed["caption"]
          and kept_on["title"] == typed["title"] and after == {"title": "", "caption": "", "kept": None},
          json.dumps({"typed": typed, "after a file refused": kept_on, "after a file opened": after}))
    ctx.close()

    # A TAKE STILL RECORDING IS LEFT BE by a file that is refused (the take is ended for a file the Pad will open).
    ctx, pg, errs = drawn(done=False)
    was = pg.evaluate(STATE)
    got = open_file(pg, as_file("not-a-drawing.json", {"name": "settings", "version": 1}))
    check("a file refused while a take is still recording leaves the take recording, and its line where it was",
          was["taking"] and got["taking"] and got["points"] == was["points"] and got["said"] == NOT_A_DRAFT, json.dumps({"before": was, "after": got}))
    ctx.close()

    # A DRAWING'S FILE THAT STILL WILL NOT GO IN: the load stops after the canvas has been cleared (made to, here: the
    # step after the clearing throws, once). The drawing that was there is laid back before anything can keep the
    # wreck over its kept copy.
    ctx, pg, errs = drawn()
    was = pg.evaluate(STATE)
    pg.evaluate("""() => { const real = resetMediaForLoad; window.__stopped = 0;
      resetMediaForLoad = function () { if (!window.__stopped) { window.__stopped = 1; throw new Error('a file that will not go in'); } return real.apply(this, arguments); }; }""")
    got = open_file(pg, as_file("stops-midway.skribl", another), wait=1500)
    stopped = pg.evaluate("() => window.__stopped")
    pg.reload(wait_until="load")
    pg.wait_for_function("() => typeof strokeGroups !== 'undefined' && !!window.SkriblDraftStore", timeout=15000)
    pg.wait_for_timeout(900)
    back = pg.evaluate(STATE)
    check("a load that stops after the canvas was cleared lays the drawing that was there back: on the canvas, by its name,"
          " \"Couldn't read that draft file\" said, its kept copy whole, and a reload brings it back",
          stopped == 1 and got["points"] == was["points"] and got["name"] == was["name"] and got["said"] == "Couldn't read that draft file"
          and got["kept"] == was["points"] and back["points"] == was["points"] and back["name"] == was["name"],
          json.dumps({"before": was, "after": got, "after a reload": back}))
    ctx.close()

    # THE AUDIT'S SECOND: two lines, both undone, a reload, and Redo had nothing (with one Undo it did).
    print("\nPAD — lines all undone are still there to Redo after a reload")
    REDO = "() => ({ lines: strokeGroups.length, redo: !document.getElementById('redoBtn').disabled, said: (() => { const t = document.getElementById('toast'); return t && !t.hidden ? t.textContent.trim() : ''; })() })"
    back2 = {}
    for undos in (1, 2):
        ctx, pg, errs = page_on(b)
        stroke(pg, [(100, 200), (300, 220)], steps=8)
        stroke(pg, [(120, 320), (320, 300)], steps=8)
        pg.click("#recordBtn")
        pg.wait_for_function("() => { try { return JSON.parse(localStorage.getItem('skribl_autosave_v1')).strokeGroups.length === 2; } catch (e) { return false; } }", timeout=10000)
        for _ in range(undos):
            pg.click("#undoBtn")
            pg.wait_for_timeout(150)
        pg.wait_for_timeout(1700)          # the write, a moment after the last change
        pg.reload(wait_until="load")
        pg.wait_for_function("() => typeof strokeGroups !== 'undefined' && !!window.SkriblDraftStore", timeout=15000)
        pg.wait_for_timeout(900)
        after = pg.evaluate(REDO)
        for _ in range(undos):
            # Pressed only while it is lit: a Redo left dark is the row's red, not half a minute's wait and a stop.
            if not pg.evaluate("() => document.getElementById('redoBtn').disabled"):
                pg.click("#redoBtn")
            pg.wait_for_timeout(150)
        back2[undos] = {"after the reload": after, "after Redo": pg.evaluate("() => strokeGroups.length"), "errors": errs[:1]}
        ctx.close()
    check("two lines both undone, then a reload: the canvas is blank as it was left, nothing is said of a draft restored,"
          " Redo is lit, and Redo twice brings both lines back (with one Undo it always did)",
          back2[1]["after the reload"]["lines"] == 1 and back2[1]["after the reload"]["redo"] and back2[1]["after Redo"] == 2
          and back2[2]["after the reload"] == {"lines": 0, "redo": True, "said": ""} and back2[2]["after Redo"] == 2
          and not back2[1]["errors"] and not back2[2]["errors"], json.dumps(back2))

    # ...AND ONLY WHERE A COPY IS KEPT AT ALL: in a Pad that keeps none (Your hand here; a post's Pad, a posted drawing
    # opened again), a drawing handed in and not touched is not work at risk, as it was not before.
    ctx = b.new_context(**DESK)
    pg = ctx.new_page()
    pg.goto(BASE + "/skribl-pad?letters=1", wait_until="load")
    pg.wait_for_function("() => typeof strokeGroups !== 'undefined' && typeof draftIsDurable === 'function'", timeout=15000)
    pg.evaluate("(d) => { loadSkribl(d, false); }", another)
    pg.wait_for_timeout(400)
    off = pg.evaluate("() => ({ keepsNone: PAD_DRAFT_OFF, points: strokes.length, kept: draftIsDurable() })")
    check("in a Pad that keeps no copy (Your hand), a drawing handed in and not touched is not counted as work at risk",
          off["keepsNone"] is True and off["points"] > 5 and off["kept"] is True, json.dumps(off))
    ctx.close()

    # THE AUDIT'S SEVENTH: a photo with no line yet is a drawing begun. Another drawing waiting, "Open it", and the
    # photo was kept nowhere (its bytes left in the store with nothing to open them).
    print("\nPAD — a photo alone is kept when another drawing is opened over it")
    ctx = b.new_context(**DESK)

    def tab(path="/skribl-pad"):
        pg = ctx.new_page()
        pg.goto(BASE + path, wait_until="load")
        pg.wait_for_function("() => typeof strokeGroups !== 'undefined' && !!window.SkriblDraftStore && !!window.SkriblSavedDrafts", timeout=15000)
        pg.evaluate("() => window.SkriblHints && window.SkriblHints.hide()")
        return pg
    one = tab()
    one.evaluate("() => localStorage.clear()")
    one.reload(wait_until="load")
    one.wait_for_function("() => typeof strokeGroups !== 'undefined' && !!window.SkriblDraftStore", timeout=15000)
    two = tab()
    stroke(one, [(100, 200), (400, 220)], steps=12)
    one.wait_for_function("() => !!localStorage.getItem('skribl_autosave_v1')", timeout=10000)
    one.wait_for_timeout(1500)
    add_photo(two)
    two.wait_for_function("() => { try { const r = JSON.parse(localStorage.getItem('skribl_autosave_v1')); return !!(r && r.photoMeta && r.photoMeta.name); } catch (e) { return false; } }", timeout=10000)
    two.wait_for_timeout(600)
    one.close()
    two.close()
    third = tab()
    third.wait_for_timeout(900)
    asked7 = third.evaluate("() => { const b = document.querySelector('.othertab'); return !!b && !b.hidden; }")
    photo7 = third.evaluate(PHOTO_ON)
    before7 = third.evaluate("() => window.SkriblSavedDrafts.list().then(l => l.length, () => -1)")
    if asked7:
        third.click(".othertab-open")
        third.wait_for_load_state("load")
        third.wait_for_function("() => typeof strokeGroups !== 'undefined' && !!window.SkriblSavedDrafts && strokes.length > 0", timeout=15000)
        third.wait_for_timeout(900)
    kept7 = third.evaluate("() => window.SkriblSavedDrafts.list().then(l => l.map(d => [d.id, d.title || '']), () => null)")
    said7 = third.evaluate("() => { const t = document.getElementById('toast'); return t && !t.hidden ? t.textContent.trim() : ''; }")
    # ...AND THE DRAFT IS THE PHOTO'S, NOT A DRAFT'S NAME OVER NOTHING: opened from Drafts, the photo is on the canvas.
    back7 = None
    if kept7 and len(kept7) == 1:
        fourth = tab("/skribl-pad?draft=" + str(kept7[0][0]))
        # A draft opened over a different drawing asks first (lib/savedrafts.js ask): the other drawing is on this
        # canvas now, so it does. Open it.
        try:
            fourth.wait_for_function("() => { const b = document.querySelector('.sdrafts-ask'); return !!b && !b.hidden; }", timeout=8000)
            fourth.click(".sdrafts-ask .othertab-open")
            fourth.wait_for_function(PHOTO_ON, timeout=8000)
        except Exception:  # noqa: BLE001 -- read below
            pass
        back7 = fourth.evaluate("() => ({ photo: " + PHOTO_ON[6:] + ", name: (photoBgImg && photoBgImg._fileName) || null, lines: strokes.length })")
        fourth.close()
    check("a photo with no line yet, and another drawing opened over it from the question: the photo's drawing is kept in"
          " Drafts first, the Pad says where it went, and opened from Drafts the photo is there",
          asked7 and photo7 and before7 == 0 and kept7 is not None and len(kept7) == 1 and "Drafts" in said7
          and back7 is not None and back7["photo"] is True and back7["lines"] == 0,
          json.dumps({"asked": asked7, "the photo on": photo7, "drafts before": before7, "drafts after": kept7, "said": said7,
                      "opened from Drafts": back7}))
    ctx.close()

    # THE AUDIT'S SIXTH: "Keep for later" files the whole drawing, or it stays waiting. It built a thin draft of its
    # own (the lines and the ground) and then removed the waiting copy, the only whole one: the name, the speed, the
    # pauses and the loop went, and a photo outright.
    print("\nPAD — Keep for later files the whole drawing, or it stays waiting")
    BAR6 = "() => { const b = document.querySelector('.othertab:not(.sdrafts-ask)'); return !!b && !b.hidden; }"
    TOAST6 = "() => { const t = document.getElementById('toast'); return t && !t.hidden ? t.textContent.trim() : ''; }"
    FILED6 = """() => window.SkriblSavedDrafts.list().then(async (l) => { const out = [];
      for (const d of l) { const r = await window.SkriblDraftStore.get('saved:' + d.id), p = (r && r.payload) || {}, f = (p.frames || [{}])[0];
        out.push({ name: p.title || null, speed: p.playSpeed, pauses: p.pauseMode, loop: p.playLoop === true,
                   lines: (f.strokes || []).length, photo: !!(f.photo && f.photo.data) }); }
      return out; }, () => null)"""

    def waiting6(make, between=None):
        """Two tabs: `make` draws in the first, a plain line in the second; both closed; a third opens, asked.
        `between`, if any, is done to the browser once both are closed."""
        ctx6 = b.new_context(**DESK)

        def tab6():
            pg = ctx6.new_page()
            pg.goto(BASE + "/skribl-pad", wait_until="load")
            pg.wait_for_function("() => typeof strokeGroups !== 'undefined' && !!window.SkriblDraftStore && !!window.SkriblSavedDrafts", timeout=15000)
            pg.evaluate("() => window.SkriblHints && window.SkriblHints.hide()")
            return pg
        first = tab6()
        first.evaluate("() => localStorage.clear()")
        first.reload(wait_until="load")
        first.wait_for_function("() => typeof strokeGroups !== 'undefined' && !!window.SkriblDraftStore", timeout=15000)
        second = tab6()
        make(first)
        first.wait_for_function("() => !!localStorage.getItem('skribl_autosave_v1')", timeout=10000)
        first.wait_for_timeout(1500)
        stroke(second, [(120, 320), (420, 340)], steps=12)
        second.wait_for_timeout(2200)
        first.close()
        second.close()
        if between:
            between(ctx6)
        third = tab6()
        try:
            third.wait_for_function(BAR6, timeout=6000)
        except Exception:  # noqa: BLE001 -- read by the row
            pass
        return ctx6, third

    def whole6(pg):
        pg.evaluate("""() => { const n = document.getElementById('skriblName'); n.value = 'Lighthouse';
            n.dispatchEvent(new Event('input')); setPauseMode('keep'); authorSpeed = 2; authorLoop = true; }""")
        stroke(pg, [(100, 200), (400, 220)], steps=12)

    ctx6, third = waiting6(whole6)
    asked6 = third.evaluate(BAR6)
    if asked6:
        third.click(".othertab-later")
        third.wait_for_function("() => { const b = document.querySelector('.othertab:not(.sdrafts-ask)'); return !b || b.hidden; }", timeout=8000)
        third.wait_for_timeout(400)
    said6 = third.evaluate(TOAST6)
    filed6 = third.evaluate(FILED6)
    check("a waiting drawing kept for later is filed whole: its name, the viewers' 2x, Keep pauses, On a loop and its line"
          " (the draft held the line and the ground alone), and the Pad says where it went",
          asked6 and filed6 == [{"name": "Lighthouse", "speed": 2, "pauses": "keep", "loop": True, "lines": 13, "photo": False}]
          and "Kept in Drafts" in said6, json.dumps({"asked": asked6, "said": said6, "filed": filed6}))
    ctx6.close()

    def photo6(pg):
        add_photo(pg)
        stroke(pg, [(100, 200), (400, 220)], steps=12)

    # ITS PHOTO GOES WITH IT, NOW THAT ITS BYTES ARE ITS OWN (the audit's fifth, Dec 24, night: each file a key of its
    # own, which the waiting copy names; verify_ownbytes has the two tabs' story). Until then this row was "it stays
    # waiting", which is still so for a copy from before, below.
    WAITING6 = "() => Object.keys(localStorage).filter(k => k.startsWith('skribl_autosave_v1:waiting:')).length"
    ctx6, third = waiting6(photo6)
    asked6 = third.evaluate(BAR6)
    if asked6:
        third.click(".othertab-later")
        try:
            third.wait_for_function("() => { const b = document.querySelector('.othertab:not(.sdrafts-ask)'); return !b || b.hidden; }", timeout=8000)
        except Exception:  # noqa: BLE001 -- read by the row
            pass
        third.wait_for_timeout(400)
    with6 = {"asked": asked6, "said": third.evaluate(TOAST6), "still asked": third.evaluate(BAR6), "filed": third.evaluate(FILED6),
             "waiting": third.evaluate(WAITING6)}
    check("...and one that names a photo is filed WITH it: the draft holds the photo and the line, the waiting copy goes, and the"
          " Pad says where it went",
          asked6 and "Kept in Drafts" in with6["said"] and not with6["still asked"] and with6["waiting"] == 0
          and len(with6["filed"] or []) == 1 and with6["filed"][0]["photo"] is True and with6["filed"][0]["lines"] == 13,
          json.dumps(with6))
    ctx6.close()

    def old_copy6(ctx6):
        """The waiting copy as one from before each file had a key of its own: it names its photo and no key."""
        pg = ctx6.new_page()
        pg.goto(BASE + "/api/skribls")
        pg.evaluate("""() => { for (const k of Object.keys(localStorage)) { if (!k.startsWith('skribl_autosave_v1:waiting:')) continue;
            const r = JSON.parse(localStorage.getItem(k)), d = JSON.parse(r.data); if (d.photoMeta) delete d.photoMeta.id;
            r.data = JSON.stringify(d); localStorage.setItem(k, JSON.stringify(r)); } }""")
        pg.close()

    ctx6, third = waiting6(photo6, between=old_copy6)
    asked6 = third.evaluate(BAR6)
    if asked6:
        third.click(".othertab-later")
        third.wait_for_timeout(900)
    stays = {"asked": asked6, "said": third.evaluate(TOAST6), "still asked": third.evaluate(BAR6), "filed": third.evaluate(FILED6),
             "waiting": third.evaluate(WAITING6)}
    check("...and one from before that, which names a photo and no key (whose the old one key's bytes are, nothing says), is not"
          " filed without it: it stays waiting, whole, the Pad says so, and nothing is filed",
          asked6 and stays["said"] == "Couldn\u2019t keep it \u2014 it stays waiting" and stays["still asked"] and stays["filed"] == []
          and stays["waiting"] == 1, json.dumps(stays))
    ctx6.close()

    # THE AUDIT'S THIRD: a photo switched off is still the drawing's. Added, switched off, a reload, and the panel
    # said "Add a photo": whether there is one and whether it shows were one question, asked of the picture's display.
    # editor_draft.js photoAttached. And off stays out of what others see: a post is built from what shows.
    print("\nPAD — a photo switched off is still the drawing's: it comes back, off; and it stays out of a post")
    PHOTO_IS = """() => ({ attached: typeof photoAttached === 'function' && photoAttached(),
      shown: !!(photoBgImg && photoBgImg.style.display !== 'none' && photoBgImg.getAttribute('src')),
      on: document.getElementById('photoToggle').getAttribute('aria-checked'),
      hidden: /Hidden/.test(document.getElementById('photoUploadBtn').textContent), lines: strokes.length })"""
    KEPT_OFF = """() => { try { const r = JSON.parse(localStorage.getItem('skribl_autosave_v1'));
      return !!(r && r.photoMeta && r.photoMeta.name && r.photoMeta.enabled === false); } catch (e) { return false; } }"""
    FLIP_IT = "() => document.getElementById('photoToggle').click()"

    def ready3(pg):
        pg.wait_for_function("() => typeof strokeGroups !== 'undefined' && !!window.SkriblDraftStore", timeout=15000)
        pg.evaluate("() => window.SkriblHints && window.SkriblHints.hide()")

    ctx, pg, errs = page_on(b)
    add_photo(pg)
    stroke(pg, [(100, 100), (240, 160), (360, 120)])
    pg.wait_for_timeout(2200)                    # the autosave's 1.2 s, and the write
    pg.evaluate(FLIP_IT)                         # nothing else is changed: the switch alone
    try:
        pg.wait_for_function(KEPT_OFF, timeout=6000)
    except Exception:  # noqa: BLE001 -- read below
        pass
    off = dict(pg.evaluate(PHOTO_IS), kept=pg.evaluate(KEPT_OFF))
    out = pg.evaluate("""() => { const a = serializeSkribl().frames[0].photo, d = serializeSkribl({ draft: true }).frames[0].photo;
      return { post: a, own: d ? { enabled: d.enabled, data: !!d.data, name: d.name } : null }; }""")
    check("switched off, the photo is still the drawing's: its row says Hidden, the kept copy says it is there and off"
          " (written by the switch alone), and what a post would send holds no photo while the person's own copy keeps"
          " it, marked off",
          off == {"attached": True, "shown": False, "on": "false", "hidden": True, "lines": off["lines"], "kept": True} and off["lines"] > 5
          and out == {"post": None, "own": {"enabled": False, "data": True, "name": "padedges-photo.png"}},
          json.dumps({"the Pad": off, "written out": out}))
    pg.reload(wait_until="load")
    ready3(pg)
    pg.wait_for_timeout(2500)                    # the photo comes back from the store
    back = pg.evaluate(PHOTO_IS)
    pg.evaluate(FLIP_IT)
    pg.wait_for_timeout(300)
    on = pg.evaluate(PHOTO_IS)
    check("...a reload brings it back as it was left, off (there, not shown, the switch off, the row Hidden, the line still"
          " drawn); and the switch turns it on again",
          back == {"attached": True, "shown": False, "on": "false", "hidden": True, "lines": off["lines"]}
          and on["attached"] and on["shown"] and on["on"] == "true" and not on["hidden"],
          json.dumps({"after the reload": back, "switched on": on}))
    # ...AND THE PERSON'S OWN COPIES KEEP IT OFF: a file, and New's Undo.
    pg.evaluate(FLIP_IT)
    pg.wait_for_timeout(300)
    try:   # its bytes are in hand (a reload reads them in again, a moment after the photo shows)
        pg.wait_for_function("() => !!photoBgImg._draftData", timeout=8000)
    except Exception:  # noqa: BLE001 -- read below
        pass
    # SAVE AS A FILE, ITS OWN WAY (the function its button ends in), and the file it writes, read: a row that built
    # the file itself passed with Save as a file writing none of the photo.
    with pg.expect_download(timeout=15000) as dl3:
        pg.evaluate("() => saveDraft()")
    with open(dl3.value.path(), encoding="utf-8") as fh:
        mine3 = json.load(fh)
    photo3 = ((mine3.get("frames") or [{}])[0].get("photo") or {})
    held3 = bool(photo3.get("data")) and photo3.get("enabled") is False
    pg.click("#menuBtn")
    pg.wait_for_timeout(400)
    pg.click("#menuNewTile")
    pg.wait_for_timeout(400)
    pg.click("#clearMenuItem")
    pg.wait_for_timeout(600)
    new3 = pg.evaluate(PHOTO_IS)
    undone = pg.evaluate("() => { const u = [...document.querySelectorAll('#toast button')].find(x => /undo/i.test(x.textContent)); if (u) u.click(); return !!u; }")
    try:   # the lines back, and the photo's row settled: waited for, not paused for
        pg.wait_for_function("(n) => strokes.length === n && typeof photoAttached === 'function' && photoAttached()", arg=off["lines"], timeout=8000)
    except Exception:  # noqa: BLE001 -- read below
        pass
    pg.wait_for_timeout(300)
    undo3 = pg.evaluate(PHOTO_IS)
    ctx.close()
    ctx, pg, errs2 = page_on(b)
    ready3(pg)
    pg.set_input_files("#draftInput", as_file("with-a-photo-off.skribl", mine3))
    try:
        pg.wait_for_function("(n) => strokes.length === n && typeof photoAttached === 'function' && photoAttached()", arg=off["lines"], timeout=8000)
    except Exception:  # noqa: BLE001 -- read below
        pass
    pg.wait_for_timeout(300)
    file3 = pg.evaluate(PHOTO_IS)
    check("...Save as a file writes the photo into the file, marked off; New takes it away and its Undo brings it back,"
          " off; and the file opens with its photo there, off",
          held3 and not new3["attached"] and undone and undo3["attached"] and not undo3["shown"] and undo3["on"] == "false"
          and file3["attached"] and not file3["shown"] and file3["on"] == "false" and file3["lines"] == off["lines"],
          json.dumps({"the file holds the photo, off": held3, "after New": new3, "after its Undo": undo3, "the file opened": file3}))
    ctx.close()
    # SWITCHED OFF WHILE ITS BYTES ARE STILL BEING READ IN (they are made smaller first, which takes a moment on a
    # phone's photo; held up here so the switch is surely inside it): the bytes are kept all the same. They were
    # dropped for good, asked of whether the photo showed: switched on again it showed, and no file or post had it.
    ctx, pg, errs4 = page_on(b)
    pg.evaluate("""() => { const real = normalizePhotoDataURL; window.__held = 0;
      normalizePhotoDataURL = function (f, o) { window.__held++; return new Promise(r => setTimeout(() => r(real(f, o)), 900)); }; }""")
    pg.set_input_files("#photoInput", PHOTO)
    pg.wait_for_function(PHOTO_ON, timeout=8000)
    pg.evaluate(FLIP_IT)                         # off, with the read still out
    early = pg.evaluate("() => ({ held: window.__held, bytes: !!photoBgImg._draftData })")
    pg.wait_for_timeout(1500)
    pg.evaluate(FLIP_IT)                         # on again
    pg.wait_for_timeout(300)
    late = pg.evaluate("""() => ({ bytes: !!photoBgImg._draftData, shown: (""" + PHOTO_ON[6:] + """),
      post: !!(serializeSkribl().frames[0].photo || {}).data })""")
    check("a photo switched off while its bytes are still being read in keeps them: switched on again it shows, and what a"
          " post would send holds it (it showed, and nothing made after had it)",
          early == {"held": 1, "bytes": False} and late == {"bytes": True, "shown": True, "post": True},
          json.dumps({"switched off mid-read": early, "switched on again": late}))
    check("no page errors around a photo switched off mid-read", not errs4, "; ".join(errs4[:2]))
    ctx.close()

    # A PHOTO ALONE, SWITCHED OFF, IS STILL A DRAWING BEGUN: not "nothing on the canvas", its copy not cleared.
    ctx, pg, errs3 = page_on(b)
    add_photo(pg)
    pg.wait_for_timeout(1800)
    pg.evaluate(FLIP_IT)
    try:
        pg.wait_for_function(KEPT_OFF, timeout=6000)
    except Exception:  # noqa: BLE001 -- read below
        pass
    pg.wait_for_timeout(600)
    alone = {"kept": pg.evaluate(KEPT_OFF), "bytes": pg.evaluate(STORE_HAS, "pad:photo")}
    pg.reload(wait_until="load")
    ready3(pg)
    pg.wait_for_timeout(2500)
    alone["after the reload"] = pg.evaluate(PHOTO_IS)
    check("a photo alone, switched off, is still a drawing begun: its copy and its bytes are kept, and a reload brings it"
          " back, off",
          alone["kept"] and alone["bytes"] is True and alone["after the reload"]["attached"] and not alone["after the reload"]["shown"]
          and alone["after the reload"]["on"] == "false", json.dumps(alone))
    check("no page errors around a photo switched off", not (errs or errs2 or errs3), "; ".join((errs + errs2 + errs3)[:2]))
    ctx.close()

    # THE AUDIT'S FOURTEENTH: a file opened with the storage refusing every write. The pill said so; the Pad's own
    # count said nothing had changed since the last write that took, and Menu > Flip left without a word.
    print("\nPAD — a save that was refused is not called kept: the way to Flip asks first")
    ctx, pg, errs = page_on(b)
    stroke(pg, [(100, 200), (400, 220)], steps=12)
    pg.click("#recordBtn")
    pg.wait_for_function("() => !!localStorage.getItem('skribl_autosave_v1')", timeout=10000)
    mine = pg.evaluate("() => { const d = serializeSkribl(); d.title = 'Paper kite'; return d; }")
    ctx.close()
    # ...A DRAWING JUST OPENED IS NOT WHAT IS KEPT until its own write takes (it counts as a change): read with
    # every write held off, so nothing can have taken.
    ctx, pg, errs = page_on(b)
    pg.evaluate("() => { window.__write = writeAutosave; writeAutosave = function () {}; }")
    open_file(pg, as_file("kite.skribl", mine), wait=900)
    unkept = pg.evaluate("() => ({ points: strokes.length, durable: draftIsDurable() })")
    check("a drawing just opened from a file is not counted as kept before its own write has taken",
          unkept["points"] > 5 and unkept["durable"] is False, json.dumps(unkept))
    ctx.close()
    ctx, pg, errs = page_on(b)
    kept_before = pg.evaluate("() => ({ durable: draftIsDurable(), slot: !!localStorage.getItem('skribl_autosave_v1') })")
    pg.evaluate("""() => { const put = window.__put = Storage.prototype.setItem;
      Storage.prototype.setItem = function (k, v) { if (k === 'skribl_autosave_v1') throw new DOMException('Full', 'QuotaExceededError'); return put.call(this, k, v); }; }""")
    got = open_file(pg, as_file("kite.skribl", mine), wait=1500)
    refused = pg.evaluate("() => ({ points: strokes.length, durable: draftIsDurable(), slot: !!localStorage.getItem('skribl_autosave_v1'),"
                          " pill: (document.querySelector('.autosave-status, #autosaveStatus, [data-autosave]') || {}).textContent || '' })")
    pg.click("#menuBtn")
    pg.click("#flipBtn")
    pg.wait_for_function("() => location.pathname.endsWith('/flip') || !document.getElementById('leaveSheet').hidden", timeout=10000)
    asked = pg.evaluate("() => ({ at: location.pathname, sheet: !document.getElementById('leaveSheet').hidden })")
    check("a file opened with the storage refusing every write: the drawing is on the canvas, nothing of it is kept, the Pad"
          " knows it (not durable), and the way to Flip asks before leaving, where it left without a word",
          kept_before == {"durable": True, "slot": False} and got["said"] == "Opened your file" and refused["points"] > 5
          and refused["durable"] is False and refused["slot"] is False and asked == {"at": "/skribl-pad", "sheet": True},
          json.dumps({"a fresh Pad": kept_before, "after the file": refused, "Menu > Flip": asked}))
    # ...AND ONCE A WRITE TAKES, IT IS KEPT AGAIN: the storage back, the sheet put away, a line drawn.
    pg.evaluate("() => { Storage.prototype.setItem = window.__put; }")
    pg.click("#leaveCancel")
    pg.evaluate("() => flushPadDraft()")
    pg.wait_for_timeout(300)
    again = pg.evaluate("() => ({ durable: draftIsDurable(), slot: !!localStorage.getItem('skribl_autosave_v1') })")
    check("...and once a write takes (the storage back, the Pad asked to keep it), it is kept and known to be",
          again == {"durable": True, "slot": True}, json.dumps(again))
    check("no page errors through a refused save", not [e for e in errs if "Quota" not in e and "Full" not in e], "; ".join(errs[:2]))
    ctx.close()
    b.close()

passed = sum(1 for ok, _ in results if ok)
bad = [name for ok, name in results if not ok]
print("\n" + "=" * 62)
print(f"{passed}/{len(results)} passed" + ("" if not bad else "\nFAILURES:\n  - " + "\n  - ".join(bad)))
sys.exit(1 if bad else 0)
