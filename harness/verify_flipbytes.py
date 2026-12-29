#!/usr/bin/env python3
"""EACH OF A FLIP'S FILES, KEPT ONCE, UNDER A KEY OF ITS OWN (Dec 26; lib/ownfile.js, lib/wrapbytes.js, flip.js flipBytes).

A flip with a photo wrote the whole of itself to this browser's store at every save, its photo inside it as text: 5 MB
for each line drawn. And there was one place there for every tab and every flip, so a flip could come back over another
tab's photo, and one that waited could not say which photo was its own. Now a save is the slot's small copy alone, and
each file's bytes go to the store once, under a key the copy names. The Pad's rows for the same are verify_ownbytes; what
no page holds and no copy names is swept by the one keeper both use (lib/othertab.js bytes(), read there).

  1. five lines over a photo: one write to the store, the photo's, set out at the pick; the copy small, and no copy of the
     drawing kept there; reopened, the same photo to the byte, and nothing written again; taken off, its bytes go.
  2. two tabs, two photos of one name (a phone names its photos alike): each flip comes back over its own.
  3. one that waits, with a photo, a song and a paper, goes to Drafts whole by Keep for later, and names no key there.
  4. a flip kept by the code before this (the whole of it in one place, named by name): its photo, its song and its paper
     come back, each gets a key of its own, and the copy names it only once it is there; opened again they are back. Where
     the store will not take them: nothing is said (they are kept, where they were), and the copy goes on naming them so.
  5. a store that will not take the photo: said (amber), and taken at the next save once it will; one emptied under a page
     that has the photo in hand is given it again, under the same key, the file it was picked from thrown away since; a
     write that hangs is given up, and tried again.
  6. a photo and a song the store would not give back, picked again by the person while it will not take them either: the
     copy goes on naming the ones that are kept, and opened again those are back.
  7. New while the photo has not come back, and its Undo: the photo comes back by itself, with no reload; one from before
     there were keys too. New and its Undo with the files in hand: under the keys they had, nothing written again.
  8. a paper's setting moved ten times: its bytes are written once; and one slow to come back is not called missing.
  9. nothing of the flip that made way: a file opened over one whose photo has not come back owes nothing of it, and one
     that will not go in leaves it owed what it was; a draft with a photo, opened over another, is never named by its key.
  THE COLD READ'S FIVE (Dec 27):
 10. one of the files this is made of does not come, one visit (a weak signal, the first open after an update): the Pad and Flip
     are drawn on and keep it, and nothing that was kept before is lost to the visit. (Without the paper's own file,
     lib/wrappaper.js, a visit lost the drawing its paper before any of this too.)
 11. a visit to Flip that cannot ask the store at all (lib/othertab.js missing; a browser that says it has no store), nothing
     touched: the next has the photo, the song and the paper, from before there were keys too.
 12. a photo and a song added again for ones the store would not give back, New pressed before their bytes have landed, then
     its Undo: they go by their own keys from there, and opened again they are the ones that were added.
 13. a wrapping paper with a gift tune, through Clear all pages and Undo clear, and through New and its Undo, while the store
     will not take a thing: it is the paper that is kept already, and it comes back.
 14. room for one photo and no more, and the old record in it: once no flip names it it goes, and the photo that would not fit
     is taken with nothing done.
 15. a store that would not answer as Flip opened is asked again (Dec 29; the Pad's own, verify_ownbytes 19): what it owed is back by itself; not
     with the pen down; not by itself where it has none; and an older tab that asks does not make its flip the newest.
 16. a long drawing kept packed (lib/pointpack.js FROM), in the Pad and in Flip: from where, the same point for point; and a visit the packer's
     own file does not come to: said, with Try again; drawn on, nothing is lost.

FLIPBYTES_ONLY=<n>[,<m>] runs those rows (calibration).
"""
import base64
import io
import json
import math
import os
import struct
import sys
import tempfile
import wave

BASE = os.environ.get("SKRIBL_BASE", "http://127.0.0.1:5001")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from assertions import make_check  # noqa: E402
import waits  # noqa: E402

try:
    from playwright.sync_api import sync_playwright
    from PIL import Image
except ImportError as exc:
    print(f"SUITE-SKIPPED: {exc}")
    print("No assertions were executed. This is NOT evidence that a flip's files are kept.")
    raise SystemExit(77)

results = []
check = make_check(results, with_detail=True)
ONLY = {x.strip() for x in os.environ.get("FLIPBYTES_ONLY", "").split(",") if x.strip()}
row = lambda n: not ONLY or str(n) in ONLY  # noqa: E731
K = "skribl_flip_autosave_v1"

# The store, from before the page's own code runs: made to refuse (`__refuse`: by verb, by the start of a key), to be slow
# (`__slow`: the same, with how long; -1, it never answers), and every write to it counted: [key, how much].
GATE = """(() => { const no = (verb, key) => { try { return ((JSON.parse(localStorage.getItem('__refuse') || '{}'))[verb] || []).some(p => String(key).indexOf(p) === 0); } catch (e) { return false; } };
  window.__puts = []; let s; Object.defineProperty(window, 'SkriblDraftStore', { configurable: true, get() { return s; },
    set(v) { if (v && v.put && !v.__gated) { const put = v.put, get = v.get;
        const slow = (verb, key) => { try { const w = (JSON.parse(localStorage.getItem('__slow') || '{}'))[verb]; return w && String(key).indexOf(w[0]) === 0 ? w[1] : 0; } catch (e) { return 0; } };
        const late = (verb, key, go) => { const ms = slow(verb, key); return ms < 0 ? new Promise(() => {}) : ms ? new Promise(r => setTimeout(r, ms)).then(go) : go(); };
        const weigh = (x) => x ? (x.blob ? x.blob.size : JSON.stringify(x).length) : 0;
        const room = (key, val) => { const most = +(localStorage.getItem('__room') || 0); return !most ? Promise.resolve() : v.keys()
          .then(ks => Promise.all(ks.filter(k => k !== key).map(k => get.call(v, k).then(weigh)))).then(ws => { if (ws.reduce((a, b) => a + b, 0) + weigh(val) > most) throw new DOMException('no room (the row)', 'QuotaExceededError'); }); };
        v.put = function (key, val) { window.__puts.push([String(key), val && val.blob ? val.blob.size : JSON.stringify(val || null).length]);
          return no('put', key) ? Promise.reject(new Error('refused by the row')) : late('put', key, () => room(key, val).then(() => put.call(v, key, val))); };
        v.get = function (key) { return no('get', key) ? Promise.reject(new Error('refused by the row')) : late('get', key, () => get.call(v, key)); };
        v.__gated = true; } s = v; } }); })()"""
PUTS = "() => window.__puts.filter(p => /^flip:/.test(p[0]))"
# The photo on the page by its own bytes, the song by its name and length, the paper by its picture and what it does, the lines.
STATE = """async () => { const sum = async (t) => { if (!t) return null; const d = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(t)); return [...new Uint8Array(d)].slice(0, 6).map(x => x.toString(16).padStart(2, '0')).join(''); };
  const p = SkriblWrapPaper.keep(); return { photo: await sum(bgImage), song: musicData ? [musicName, musicData.length] : null, paper: p && p.fresh ? await sum(p.fresh.picture) : null,
    lines: frames.reduce((n, f) => n + f.strokeGroups.length, 0) }; }"""
TUNE = "() => { const p = SkriblWrapPaper.keep(); return p && p.tune ? [p.tune.name, p.tune.data.length] : null; }"
COPY = "() => { const t = localStorage.getItem('" + K + "'), d = JSON.parse(t || 'null'); return d && { size: t.length, data: /data:(image|audio)/.test(t), photo: d.photo && [d.photo.name, d.photo.id || null], song: d.musicMeta && [d.musicMeta.name, d.musicMeta.id || null], paper: d.wrap && (d.wrap.id || null), inStore: !!d.mediaInIdb }; }"
# AS THE CODE BEFORE THIS LEFT ONE: the whole flip in one place, its song's bytes beside it, and a copy that names each by its
# name alone (the paper by nothing but its lengths). The page writes no more.
OLDEN = """([k]) => { const S = SkriblDraftStore, whole = serializeFlip({ recipes: true }), lite = JSON.parse(localStorage.getItem(k)), blob = musicData ? musicBytes() : null;
  whole.music = null; for (const m of [lite.photo, lite.musicMeta, lite.wrap]) if (m) delete m.id; flipSlot.write = () => {};
  return S.keys().then(ks => Promise.all(ks.filter(x => /^flip:/.test(x)).map(x => S.del(x)))).then(() => S.put('flip:draft', { json: JSON.stringify(whole), savedAt: 1 }))
    .then(() => blob && S.put('flip:music', { blob, name: musicName, savedAt: 1 })).then(() => localStorage.setItem(k, JSON.stringify(lite))); }"""
PILL = "() => { const p = document.getElementById('autosaveStatus'), t = document.getElementById('autosaveStatusText'); return p && !p.hidden ? t.textContent.trim() : ''; }"
KEPT = "() => !_flipDirty && _mediaSpillState !== 'saving'"
ASKED = "() => [...document.querySelectorAll('.othertab')].some(b => !b.hidden)"
WAITS = "() => Object.keys(localStorage).filter(k => k.indexOf('" + K + ":waiting:') === 0).length"


def picture(rgb, seed=0, size=(900, 700)):
    """A photo of some weight, no two seeds alike."""
    im = Image.effect_noise(size, 60 + seed).convert("RGB")
    im.paste(rgb, (0, 0, size[0] // 2, size[1] // 2))
    o = io.BytesIO()
    im.save(o, "JPEG", quality=90)
    return o.getvalue()


def song(seconds=0.8, rate=8000, f=6.0):
    o = io.BytesIO()
    with wave.open(o, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(b"".join(struct.pack("<h", int(9000 * math.sin(i / f))) for i in range(int(rate * seconds))))
    return o.getvalue()


RED, BLUE, SONG = picture((220, 40, 40)), picture((40, 70, 220), 9), song()


class Tab:
    """A page of Flip in `ctx`."""

    def __init__(self, ctx):
        self.pg, self.errs = ctx.new_page(), []
        self.pg.on("pageerror", lambda e: self.errs.append(str(e)[:160]))
        self.pg.set_viewport_size({"width": 1100, "height": 860})
        self.go()

    def go(self):
        self.pg.goto(BASE + "/flip", wait_until="load")
        self.up()
        return self

    def up(self):
        self.pg.wait_for_function("() => window.__skriblBoot && window.__skriblBoot.flip && !!window.SkriblSavedDrafts", timeout=20000)
        self.pg.evaluate("() => { if (window.SkriblHints) SkriblHints.hide(); }")
        self.until("() => !_mediaFetchPending && !flipWrap.seeking()")
        self.pg.wait_for_timeout(400)

    def until(self, question, ms=12000):
        try:
            self.pg.wait_for_function(question, timeout=ms)
            return True
        except Exception:  # noqa: BLE001 -- the row says what is there
            return False

    def refuse(self, **verbs):
        self.pg.evaluate("(v) => localStorage.setItem('__refuse', JSON.stringify(v))", verbs)
        return self

    def slow(self, **verbs):
        self.pg.evaluate("(v) => localStorage.setItem('__slow', JSON.stringify(v))", verbs)
        return self

    def photo(self, data=RED, name="image.jpg"):
        self.pg.set_input_files("#imageInput", files=[{"name": name, "mimeType": "image/jpeg", "buffer": data}])
        self.until("() => !!bgImage && !flipMediaBusy()")
        return self.kept()

    def song(self, name="loop.wav"):
        self.pg.set_input_files("#musicInput", files=[{"name": name, "mimeType": "audio/wav", "buffer": SONG}])
        self.until("() => !!musicData && !flipMediaBusy() && !pendingMusicMeta && !!currentAudioBuffer")
        return self.kept()

    def paper(self):
        self.pg.evaluate("(u) => Promise.resolve(SkriblWrapPaper.fresh({ picture: u, drawing: { version: 2, frames: [{ strokes: [] }] } })).then(() => scheduleSave())",
                         "data:image/jpeg;base64," + base64.b64encode(picture((255, 210, 230), 3, (300, 220))).decode())
        self.until("() => { const k = SkriblWrapPaper.keep(); return !!(k && k.fresh); }")
        return self.kept()

    def tune(self):
        self.pg.evaluate("(u) => { SkriblWrapPaper.setTune({ data: u, seconds: 0.8, name: 'a gift', of: 0.8 }); scheduleSave(); }",
                         "data:audio/wav;base64," + base64.b64encode(SONG).decode())
        return self.kept()

    def without(self, *files):
        """From here a visit lacks these of the page's own files."""
        self.pg.unroute_all(behavior="ignoreErrors")
        for f in files:
            self.pg.route("**/" + f + "*", lambda r: r.abort())
        return self

    def line(self, dy=0):
        bx = self.pg.locator("#pad").bounding_box()
        x, y = bx["x"] + bx["width"] * 0.3, bx["y"] + bx["height"] * 0.35 + dy
        self.pg.mouse.move(x, y)
        self.pg.mouse.down()
        for k in range(12):
            self.pg.mouse.move(x + k * 6, y + (k % 3) * 3)
        self.pg.mouse.up()
        return self.kept()

    def kept(self):
        self.pg.wait_for_timeout(150)
        self.until(KEPT, 15000)
        self.pg.wait_for_timeout(250)
        return self

    def ask(self, js, *a):
        return self.pg.evaluate(js, *a)


PAD = "skribl_autosave_v1"
PAD_STATE = "() => { const k = window.SkriblWrapPaper && SkriblWrapPaper.keep(); return { lines: strokeGroups.length, paper: k && k.fresh ? k.fresh.picture.length : null, tune: k && k.tune ? k.tune.data.length : null }; }"


def pad(pg, *missing, paper=True):
    """The Pad opened in `pg`, without the files named."""
    pg.unroute_all(behavior="ignoreErrors")
    for f in missing:
        pg.route("**/" + f + "*", lambda r: r.abort())
    pg.goto(BASE + "/skribl-pad", wait_until="load")
    pg.wait_for_function("() => typeof strokes !== 'undefined' && " + ("!!window.SkriblWrapPaper" if paper else "true"), timeout=20000)
    pg.wait_for_timeout(1500)
    pg.evaluate("() => { if (window.SkriblHints) SkriblHints.hide(); }")


def pad_line(pg, dy=0):
    if pg.locator("#addTakePill").is_visible():        # a drawing that has come back is drawn on from its Keep drawing
        pg.click("#addTakePill")
        pg.wait_for_timeout(400)
    bx = pg.locator("#canvas").bounding_box()
    x, y = bx["x"] + bx["width"] * 0.3, bx["y"] + bx["height"] * 0.35 + dy
    pg.mouse.move(x, y)
    pg.mouse.down()
    for k in range(12):
        pg.mouse.move(x + k * 6, y + (k % 3) * 3)
    pg.mouse.up()
    pg.wait_for_timeout(1800)


with sync_playwright() as p:
    b = p.chromium.launch()

    def browser():
        ctx = b.new_context(service_workers="block")
        ctx.add_init_script(GATE)
        return ctx

    def end(n, ctx, *tabs):
        errs = [e for t in tabs for e in t.errs]
        check(f"row {n}: no page errors", not errs, str(errs[:3]))
        ctx.close()

    if row(1):
        ctx = browser()
        t = Tab(ctx)
        t.pg.set_input_files("#imageInput", files=[{"name": "image.jpg", "mimeType": "image/jpeg", "buffer": RED}])
        t.pg.wait_for_function("() => !!bgImage", timeout=12000, polling=20)
        early = t.ask("() => ({ written: window.__puts.length, saved: !_flipDirty })")
        t.kept()
        check("a photo's bytes set out for the store as it is picked, before the save that names them", early == {"written": 1, "saved": False}, json.dumps(early))
        for i in range(5):
            t.line(i * 26)
        puts, copy, was = t.ask(PUTS), t.ask(COPY), t.ask(STATE)
        keys = t.ask(waits.FLIP_KEYS)
        check("five lines drawn over a photo: its bytes are written to the store once, as the file it is, and nothing else goes"
              " there; the copy each save writes is small, holds no picture, and names it",
              len(puts) == 1 and puts[0][1] == len(RED) and keys == [puts[0][0]] and copy["photo"] == ["image.jpg", puts[0][0].split(":", 2)[2]]
              and copy["size"] < 20000 and not copy["data"] and copy["inStore"] and was["lines"] == 5,
              json.dumps({"written": puts, "the photo": len(RED), "in the store": keys, "the copy": copy}))
        t.go()
        now = t.ask(STATE)
        t.line(150)
        check("...opened again it is the same photo to the byte, and neither that nor another line writes it again",
              now == was and t.ask(PUTS) == [] and t.ask(waits.FLIP_KEYS) == keys, json.dumps({"left": was, "back": now, "written": t.ask(PUTS)}))
        t.pg.wait_for_timeout(5500)               # (past the sweep every opening makes)
        t.ask("() => removeBgImage()")
        left = waits.flip_let_go(t.pg)
        check("...and taken off the page, its bytes go too, a few seconds on, with nothing else done", left == [], str(left))
        end(1, ctx, t)

    if row(2):
        ctx = browser()
        one, two = Tab(ctx), Tab(ctx)
        one.photo(RED).line()
        two.photo(BLUE).line(60).line(90)
        reds, blues = one.ask(STATE), two.ask(STATE)
        one.pg.close()
        two.pg.close()
        t = Tab(ctx)
        t.until(ASKED)
        first = t.ask(STATE)
        with t.pg.expect_navigation(wait_until="load", timeout=30000):
            t.pg.click(".othertab-open")
        t.up()
        then = t.ask(STATE)
        check("two tabs, a photo in each, both files named image.jpg: opened again, each flip is over its own photo",
              reds["photo"] != blues["photo"] and first == blues and then == reds, json.dumps({"kept": [reds, blues], "the newest": first, "the other": then}))
        end(2, ctx, one, two, t)

    if row(3):
        ctx = browser()
        one, two = Tab(ctx), Tab(ctx)
        one.photo().song().paper().line()
        was = one.ask(STATE)
        two.line(70)
        one.pg.close()
        two.pg.close()
        t = Tab(ctx)
        t.until(ASKED)
        t.pg.click(".othertab-later")
        for _ in range(40):
            if t.ask(WAITS) == 0:
                break
            t.pg.wait_for_timeout(200)
        filed = t.ask("""async () => { const l = await SkriblSavedDrafts.list(), out = []; for (const d of l) { const p = (await SkriblDraftStore.get('saved:' + d.id)).payload;
            out.push({ photo: /^data:image/.test(p.bgImage || ''), song: /^data:audio/.test(p.music || ''), paper: !!(p.wrap && p.wrap.paper && p.wrap.paper.fresh && /^data:image/.test(p.wrap.paper.fresh.picture)),
              names: [p.photo && p.photo.id, p.musicMeta && p.musicMeta.id, p.wrap && p.wrap.id, p.wrap && p.wrap.paper && p.wrap.paper.left, p.mediaInIdb, p.mediaOmitted].filter(Boolean).length }); } return out; }""")
        waiting = t.ask(WAITS)
        did = t.ask("() => SkriblSavedDrafts.list().then(l => l.length ? l[0].id : '')")
        t.pg.goto(BASE + "/flip?draft=" + did, wait_until="load")
        t.up()
        if t.ask("() => { const q = document.querySelector('.sdrafts-ask'); return !!q && !q.hidden; }"):
            t.pg.click(".sdrafts-ask .othertab-open")
        t.until("() => !!bgImage && !!musicData")
        t.pg.wait_for_timeout(600)
        back = t.ask(STATE)
        check("a flip that waits, with a photo, a song and a wrapping paper: Keep for later files it whole, holding all three"
              " itself and naming no key, and opened from Drafts it is as it was left",
              filed == [{"photo": True, "song": True, "paper": True, "names": 0}] and waiting == 0 and back == was,
              json.dumps({"filed": filed, "waiting": waiting, "left": was, "opened": back}))
        end(3, ctx, one, two, t)

    if row(4):
        ctx = browser()
        t = Tab(ctx).photo().song().paper().line()
        was = t.ask(STATE)
        t.ask(OLDEN, [K])
        old = t.ask(COPY)
        t.go()
        back, soon = t.ask(STATE), t.ask(COPY)
        # Each of its own, a moment later: written, and only then named.
        t.until("() => { const d = JSON.parse(localStorage.getItem('" + K + "')); return !!(d.photo.id && d.musicMeta.id && d.wrap.id); }", 15000)
        t.kept()
        named, keys = t.ask(COPY), t.ask(waits.FLIP_KEYS)
        ours = ["flip:photo:" + str(named["photo"][1]), "flip:music:" + str(named["song"][1]), "flip:wrap:" + str(named["paper"])]
        check("a flip kept by the code before this, its files named by name alone: all three are back as it opens, and a moment"
              " later each has a key of its own, which the copy names",
              old["photo"] == ["image.jpg", None] and old["song"] == ["loop.wav", None] and old["paper"] is None and back == was
              and all(o in keys for o in ours), json.dumps({"as it was kept": old, "left": was, "back": back, "then": named, "in the store": keys}))
        # The old places are nobody's to delete outright (a page of that code may be open): moved, and remembered.
        for _ in range(48):
            keys = t.ask(waits.FLIP_KEYS)
            if "flip:draft" not in keys and "flip:music" not in keys:
                break
            t.pg.wait_for_timeout(250)
        went = t.ask("([k]) => Object.keys(JSON.parse(localStorage.getItem(k + ':old') || '{}')).sort()", [K])
        t.go()
        again = t.ask(STATE)
        check("...the old places are cleared for good, what was there moved and remembered, never thrown away; and opened"
              " again it is all there still", "flip:draft" not in keys and "flip:music" not in keys and went == ["flip:draft", "flip:music"] and again == was,
              json.dumps({"in the store": keys, "remembered": went, "opened again": again}))
        end(4, ctx, t)
        ctx = browser()
        t = Tab(ctx).photo().line()
        was = t.ask(STATE)
        t.ask(OLDEN, [K])
        t.refuse(put=["flip:"]).go()
        t.pg.wait_for_timeout(5500)               # (its own key is tried for behind everything, three seconds in)
        tried = [k for k, _ in t.ask(PUTS) if k.startswith("flip:photo:")]     # (the old place itself is moved meanwhile)
        t.line(60)
        said, copy = t.ask(PILL), t.ask(COPY)
        t.go()
        now = t.ask(STATE)
        check("...and where the store will not take them under keys of their own, nothing is said of it (they are kept, where they"
              " were): the copy goes on naming them as it did, and opened again they are back",
              len(tried) > 0 and said == "Saved" and copy["photo"] == ["image.jpg", None] and now == {**was, "lines": 2},
              json.dumps({"tried": len(tried), "the pill": said, "the copy": copy, "opened again": now}))
        end("4, refused", ctx, t)

    if row(5):
        ctx = browser()
        t = Tab(ctx).refuse(put=["flip:"])
        # (Picked from files on a real disk, which go in a moment: downloads, tidied away.)
        with tempfile.TemporaryDirectory() as where:
            for name, data, field in (("image.jpg", RED, "#imageInput"), ("loop.wav", SONG, "#musicInput")):
                path = os.path.join(where, name)
                with open(path, "wb") as f:
                    f.write(data)
                t.pg.set_input_files(field, path)
            t.until("() => !!bgImage && !!musicData && !!currentAudioBuffer && !flipMediaBusy()")
            t.kept()
        t.line()
        said, state = t.ask(PILL), t.ask("() => _mediaSpillState")
        t.refuse().line(40)
        took, now, keys = t.ask(PILL), t.ask("() => _mediaSpillState"), t.ask(waits.FLIP_KEYS)
        check("a store that will not take the photo and the song: the pill says so and stays; the next save tries again, and once"
              " they are taken says Saved", said == "Saved without media" and state == "failed" and now == "durable" and took == "Saved" and len(keys) == 2,
              json.dumps({"refused": [said, state], "then": [took, now], "in the store": keys}))
        t.ask("(ks) => { _askedAt = -1e12; return Promise.all(ks.map(k => SkriblDraftStore.del(k))); }", keys)
        t.line(80)
        for _ in range(20):
            if t.ask(waits.FLIP_KEYS) == keys:
                break
            t.pg.wait_for_timeout(200)
        copy = t.ask(COPY)
        check("...and emptied under a page that has them in hand, the store is given both again, under the keys the copy names (the"
              " files they were picked from are long gone)",
              t.ask(waits.FLIP_KEYS) == keys == sorted(["flip:photo:" + str(copy["photo"][1]), "flip:music:" + str(copy["song"][1])]),
              json.dumps({"was": keys, "is": t.ask(waits.FLIP_KEYS), "the copy": copy}))
        t.slow(put=["flip:photo", -1])                  # (WebKit on a phone can hang a write for good)
        t.pg.set_input_files("#imageInput", files=[{"name": "image.jpg", "mimeType": "image/jpeg", "buffer": BLUE}])
        t.pg.wait_for_timeout(1800)
        out = [t.ask(PILL), t.ask("() => _mediaSpillState")]
        gave = t.until("() => _mediaSpillState === 'failed'", 16000)
        then = t.ask(PILL)
        t.slow().line(110)
        check("a write that hangs: the pill says it is saving, for twelve seconds, then that the photo is not kept; the next save"
              " writes it, and says Saved", out == ["Saving\u2026", "saving"] and gave and then == "Saved without media"
              and [t.ask(PILL), t.ask("() => _mediaSpillState")] == ["Saved", "durable"], json.dumps({"out": out, "given up": gave, "then": then, "at last": t.ask(PILL)}))
        end(5, ctx, t)

    if row(6):
        ctx = browser()
        t = Tab(ctx).photo().song().line()
        was, named = t.ask(STATE), t.ask(COPY)
        t.refuse(get=["flip:"], put=["flip:"]).go()
        missing = t.ask(STATE)
        t.photo(RED).song()                  # the same files, added again by hand; the store will not take them either
        t.line(50)
        said = t.ask(COPY)
        t.pg.close()
        t = Tab(ctx)
        t.refuse().go()                      # (the store answers from here)
        back = t.ask(STATE)
        check("a photo and a song the store would not give back, added again by hand and not taken: the copy goes on naming the"
              " ones that are kept, and opened again those are back, with both lines",
              missing["photo"] is None and missing["song"] is None and said["photo"] == named["photo"] and said["song"] == named["song"]
              and back == {**was, "lines": 2}, json.dumps({"kept as": [named["photo"], named["song"]], "named then": [said["photo"], said["song"]], "back": back}))
        # ...and once their own bytes have landed, they are named by their own keys, and the ones before go.
        t.refuse(get=["flip:"]).go()
        t.slow(put=["flip:", 1800])          # (landing after the pick's own save, and nothing done from there)
        t.photo(RED).song()
        alone = t.until("() => { const d = JSON.parse(localStorage.getItem('" + K + "')); return !!d.photo.id && d.photo.id !== '" + str(named["photo"][1])
                        + "' && !!d.musicMeta.id && d.musicMeta.id !== '" + str(named["song"][1]) + "'; }", 8000)
        t.slow().line(90)
        new = t.ask(COPY)
        ours = sorted(["flip:photo:" + str(new["photo"][1]), "flip:music:" + str(new["song"][1])])
        for _ in range(48):
            keys = t.ask(waits.FLIP_KEYS)
            if keys == ours:
                break
            t.pg.wait_for_timeout(250)
        check("...and taken, each is named by a key of its own as it lands, with nothing else done, and the ones before are let go",
              alone and new["photo"][1] != named["photo"][1] and new["song"][1] != named["song"][1] and keys == ours,
              json.dumps({"by itself": alone, "before": [named["photo"], named["song"]], "now": [new["photo"], new["song"]], "in the store": keys}))
        end(6, ctx, t)

    if row(7):
        UNDO = "() => { const a = [...document.querySelectorAll('.toast-action')].find(x => x.textContent.trim() === 'Undo'); a.click(); }"
        for how in ("by its key", "by its name alone, from before there were keys"):
            ctx = browser()
            t = Tab(ctx).photo().line()
            was = t.ask(STATE)
            if how != "by its key":
                t.ask(OLDEN, [K])
            t.refuse(get=["flip:"]).go()
            t.ask("() => newSkriblWithUndo()")
            t.pg.wait_for_timeout(1500)                    # ...and the empty page has been saved
            t.refuse()
            t.ask(UNDO)
            t.until("() => !!bgImage")
            t.kept()
            now, asked = t.ask(STATE), t.ask("() => [!!pendingPhotoMeta, document.getElementById('autosaveStatusText').textContent.trim()]")
            check(f"New while the photo, named {how}, has not come back, and its Undo: the lines are back, and the photo with them, by itself",
                  now == was and asked[0] is False, json.dumps({"left": was, "after Undo": now, "asked of the person": asked}))
            end("7, " + how, ctx, t)
        # WITH THE FILES IN HAND, New pressed while the song is still on its way to the store, and past the sweep.
        ctx = browser()
        t = Tab(ctx).photo().line()
        t.slow(put=["flip:music", 2500])
        t.pg.set_input_files("#musicInput", files=[{"name": "loop.wav", "mimeType": "audio/wav", "buffer": SONG}])
        t.until("() => !!musicData && !flipMediaBusy() && !!currentAudioBuffer")
        was, puts = t.ask(STATE), t.ask(PUTS)
        t.ask("() => newSkriblWithUndo()")
        t.pg.wait_for_timeout(6600)                        # (the chip's Undo is up for seven; what nobody holds goes at five)
        empty, keys = t.ask(STATE), t.ask(waits.FLIP_KEYS)
        t.ask(UNDO)
        t.until("() => !!bgImage && !!musicData")
        t.kept()
        now, copy = t.ask(STATE), t.ask(COPY)
        check("New with a photo and a song in hand, and its Undo: both are back under the keys they had, and neither is written"
              " again, the song's write having landed meanwhile",
              empty["photo"] is None and empty["song"] is None and now == was and len(puts) == 2 and t.ask(PUTS) == puts
              and keys == sorted(p[0] for p in puts) == t.ask(waits.FLIP_KEYS) and ["flip:photo:" + str(copy["photo"][1]), "flip:music:" + str(copy["song"][1])] == [p[0] for p in puts]
              and t.ask("() => _mediaSpillState") == "durable",
              json.dumps({"left": was, "after Undo": now, "written": [puts, t.ask(PUTS)], "in the store while it was away": keys, "the copy": copy}))
        t.go()
        check("...and opened again it is all there", t.ask(STATE) == was, json.dumps(t.ask(STATE)))
        end(7, ctx, t)

    if row(8):
        ctx = browser()
        t = Tab(ctx).paper().line()
        for i in range(10):
            t.ask("(v) => { const k = SkriblWrapPaper.keep(); SkriblWrapPaper.restore(Object.assign({}, k, { see: v })); scheduleSave(); }", 5 + i * 5)
            t.kept()
        puts, keys = t.ask(PUTS), t.ask(waits.FLIP_KEYS)
        t.go()
        see = t.ask("() => (SkriblWrapPaper.keep() || {}).see")
        check("a wrapping paper made see-through ten times over, a save after each: its bytes are written once, and it comes back"
              " as it was left", len(puts) == 1 and len(keys) == 1 and see == 50, json.dumps({"written": puts, "in the store": keys, "see-through": see}))
        # SLOW TO COME BACK: what is on its way is not missing.
        t.slow(get=["flip:wrap", 3000])
        t.pg.goto(BASE + "/flip", wait_until="load")
        t.pg.wait_for_function("() => window.__skriblBoot && window.__skriblBoot.flip && !!window.SkriblSavedDrafts", timeout=20000)
        t.line(70)
        meanwhile = [t.ask(PILL), t.ask("() => !!flipWrap.seeking()"), t.ask(COPY)["paper"]]
        t.until("() => !flipWrap.seeking()")
        t.pg.wait_for_timeout(300)
        came = t.ask("() => { const k = SkriblWrapPaper.keep(); return !!(k && k.fresh && k.fresh.picture); }")
        check("a paper slow to come back, a line drawn meanwhile: the pill says Saved, the copy goes on naming it, and it comes",
              meanwhile == ["Saved", True, keys[0].split(":", 2)[2]] and came, json.dumps({"meanwhile": meanwhile, "it came": came}))
        end(8, ctx, t)
    if row(9):
        ctx = browser()
        t = Tab(ctx).line().line(40)
        two = t.ask("() => JSON.stringify(serializeFlip())")          # a flip of two lines and no photo, saved as a file
        ctx.close()
        ctx = browser()
        t = Tab(ctx).photo().line()
        was, named = t.ask(STATE), t.ask(COPY)["photo"]
        t.refuse(get=["flip:"]).go()
        # A FILE THAT WILL NOT GO IN, its pages in by then (made to stop late, once, as verify_flipedges makes it).
        t.ask("""() => { const W = SkriblWrapPaper, real = W.restore; let n = 0;
          W.restore = function () { if (!n++) throw new Error('a file that stops going in'); return real.apply(this, arguments); }; }""")
        t.pg.set_input_files("#draftInput", files=[{"name": "stops.skribl", "mimeType": "application/octet-stream", "buffer": two.encode()}])
        t.until("() => /Could not read file/.test(document.getElementById('flipChip').textContent)")
        t.pg.wait_for_timeout(200)
        t.kept()
        still = t.ask(COPY)
        t.refuse().go()
        back = t.ask(STATE)
        check("a file that will not go in, opened over a flip whose photo has not come back: the flip is still owed it, names it,"
              " and opened again it is there", still["photo"] == named and back == was, json.dumps({"named": named, "then": still["photo"], "opened again": back}))
        t.refuse(get=["flip:"]).go()
        t.pg.set_input_files("#draftInput", files=[{"name": "two.skribl", "mimeType": "application/octet-stream", "buffer": two.encode()}])
        t.until("() => frames.reduce((n, f) => n + f.strokeGroups.length, 0) === 2")
        t.pg.wait_for_timeout(200)
        t.kept()
        copy, said, card = t.ask(COPY), t.ask(PILL), t.ask("() => !!pendingPhotoMeta")
        t.refuse().go()
        now = t.ask(STATE)
        check("a file opened over it, with no photo of its own: it owes nothing of the last one's, nothing is said to be missing, and"
              " opened again it has none (the last one's was laid under its pages)",
              copy["photo"] is None and not copy["inStore"] and said == "Saved" and not card and now == {"photo": None, "song": None, "paper": None, "lines": 2},
              json.dumps({"the copy": copy, "the pill": said, "a card asks": card, "opened again": now}))
        end(9, ctx, t)
        ctx = browser()
        t = Tab(ctx).photo(BLUE, "sky.jpg").line()
        did = t.ask("async () => (await SkriblSavedDrafts.save()).id")
        t.ask("() => newSkriblWithUndo()")
        t.photo(RED, "hill.jpg").line(30).line(60)
        at = t.ask("""async (id) => { const p = (await SkriblDraftStore.get('saved:' + id)).payload, was = flipCopy().photo; applyFlipDraftObject(p);
            const c = flipCopy(); return { was: [was.name, was.id], now: [c.photo.name, c.photo.id || null] }; }""", did)
        t.pg.wait_for_timeout(200)
        t.kept()
        under = t.ask("() => " + waits.FLIP_FILE + "('photo').then(r => r && r.blob ? [r.name, r.blob.size] : null)")
        check("a draft with a photo opened over a flip with another: the copy says its photo by a key of its own from the first"
              " moment, never by the other's, and what is under that key is its photo",
              at["was"][0] == "hill.jpg" and at["now"][0] == "sky.jpg" and bool(at["now"][1]) and at["now"][1] != at["was"][1] and under == ["sky.jpg", len(BLUE)],
              json.dumps({"at once": at, "kept": under, "the photo": len(BLUE)}))
        end("9, a draft", ctx, t)

    if row(10):
        ctx = browser()
        pg, errs = ctx.new_page(), []
        pg.on("pageerror", lambda e: errs.append(str(e)[:160]))
        pg.set_viewport_size({"width": 1100, "height": 860})
        pad(pg)
        pad_line(pg)
        pg.evaluate("([u, a]) => Promise.resolve(SkriblWrapPaper.fresh({ picture: u, drawing: { version: 2, frames: [{ strokes: [] }] } })).then(() => { SkriblWrapPaper.setTune({ data: a, seconds: 0.8, name: 'a gift', of: 0.8 }); scheduleAutosave(); })",
                    ["data:image/jpeg;base64," + base64.b64encode(picture((255, 210, 230), 3, (300, 220))).decode(), "data:audio/wav;base64," + base64.b64encode(SONG).decode()])
        pg.wait_for_timeout(2500)
        was = pg.evaluate(PAD_STATE)
        key = pg.evaluate("(k) => JSON.parse(localStorage.getItem(k)).wrap.id", PAD)
        pad(pg, "lib/wrapbytes.js")
        came = pg.evaluate("() => strokeGroups.length")
        pad_line(pg, 60)
        said = pg.evaluate("(k) => { const d = JSON.parse(localStorage.getItem(k)); return [d.strokeGroups ? d.strokeGroups.length : null, d.wrap && d.wrap.id]; }", PAD)
        pill = pg.evaluate(PILL)
        pg.wait_for_timeout(5500)
        pad(pg)
        now = pg.evaluate(PAD_STATE)
        check("the Pad opened once without lib/wrapbytes.js: the drawing is there and drawn on, the line is kept, the copy goes on naming the"
              " paper and the pill says it is not all here; opened again whole, both lines are back, and the paper with its picture and its tune",
              was["paper"] and was["tune"] and came == 1 and said[1] == key and bool(key) and pill == "Saved without media" and now == {**was, "lines": 2} and not errs,
              json.dumps({"kept": was, "opened with": came, "the copy then": said, "its key": key, "the pill": pill, "opened again": now, "errors": errs[:2]}))
        # AND ONE THAT WAS SO BEFORE ANY OF THIS: without the paper's own file, the first save of the visit said no paper.
        pad(pg, "lib/wrappaper.js", paper=False)
        pad_line(pg, 90)
        said, pill = pg.evaluate("(k) => { const d = JSON.parse(localStorage.getItem(k)); return d.wrap && d.wrap.id; }", PAD), pg.evaluate(PILL)
        pg.wait_for_timeout(5500)
        pad(pg)
        now = pg.evaluate(PAD_STATE)
        check("...and once without lib/wrappaper.js, where there is no paper to ask: the copy goes on saying what it said, the pill says it is"
              " not all here, and opened again whole it is there", said == key and pill == "Saved without media" and now == {**was, "lines": 3} and not errs,
              json.dumps({"named": said, "its key": key, "the pill": pill, "opened again": now, "errors": errs[:2]}))
        ctx.close()
        for gone in ("lib/ownfile.js", "lib/wrapbytes.js", "lib/wrappaper.js"):
            ctx = browser()
            t = Tab(ctx).photo().song().paper().tune().line()
            was, tune, named = t.ask(STATE), t.ask(TUNE), t.ask(COPY)
            t.without(gone).go()
            here = t.ask("() => frames.reduce((n, f) => n + f.strokeGroups.length, 0)")
            t.line(60)
            then = t.ask(COPY)
            t.pg.wait_for_timeout(5600)
            said = t.ask(PILL)
            t.without().go()
            now = t.ask(STATE)
            check(f"Flip opened once without {gone}: it opens, is drawn on, and says it is not all here; opened again whole, the photo, the"
                  " song and the paper are the ones that were kept, and both lines are there; and the copy it left names all three as they were",
                  here == 1 and [then[k] for k in ("photo", "song", "paper")] == [named[k] for k in ("photo", "song", "paper")] and all(named[k] for k in ("photo", "song", "paper")) and said == ("Media missing" if gone != "lib/wrappaper.js" else "Saved without media") and now == {**was, "lines": 2} and t.ask(TUNE) == tune and bool(tune),
                  json.dumps({"kept": was, "the pill": said, "named": [named, then], "opened again": now, "its tune": [tune, t.ask(TUNE)]}))
            end("10, " + gone, ctx, t)
        # ...a ready-made paper too, which has nothing in the store to be asked for.
        ctx = browser()
        t = Tab(ctx).line()
        t.ask("() => Promise.resolve(SkriblWrapPaper.choose('plaid')).then(() => scheduleSave())")
        t.kept()
        t.without("lib/wrappaper.js").go()
        t.line(60)
        t.without().go()
        name = t.ask("() => (SkriblWrapPaper.keep() || {}).name || SkriblWrapPaper.state().name")
        check("a flip in a ready-made paper, opened once without lib/wrappaper.js and drawn on: opened again whole it is in it still", name == "plaid", str(name))
        end("10, ready-made", ctx, t)

    if row(11):
        for how in ("lib/othertab.js missing", "no store in the browser", "lib/othertab.js missing, a flip from before there were keys"):
            ctx = browser()
            t = Tab(ctx).photo().song().paper().line()
            was = t.ask(STATE)
            if "before" in how:
                t.ask(OLDEN, [K])
            t.pg.close()
            u = ctx.new_page()
            if "no store" in how:
                u.add_init_script("Object.defineProperty(window, 'indexedDB', { configurable: true, value: undefined });")
            else:
                u.route("**/lib/othertab.js*", lambda r: r.abort())
            u.goto(BASE + "/flip", wait_until="load")
            u.wait_for_function("() => window.__skriblBoot && window.__skriblBoot.flip", timeout=20000)
            u.wait_for_timeout(2600)                  # (opening it saves it, by itself, and nothing is touched)
            said = u.evaluate(COPY)
            u.close()
            t = Tab(ctx)
            now = t.ask(STATE)
            t.pg.wait_for_timeout(6500)               # (past the sweep every opening makes, and once more)
            t.go()
            then = t.ask(STATE)
            check(f"Flip opened once with {how}, and nothing touched: the copy goes on naming what it named, and the visits after have the"
                  " photo, the song and the paper", said["inStore"] and now == was and then == was,
                  json.dumps({"kept": was, "the copy that visit left": said, "the next": now, "and the one after": then}))
            end("11, " + how, ctx, t)
        # ...and a photo added in such a visit is kept as it always was, in the copy itself; what is not touched is still named.
        ctx = browser()
        t = Tab(ctx).photo().song().paper().line()
        was, named = t.ask(STATE), t.ask(COPY)
        t.pg.close()
        u = ctx.new_page()
        u.add_init_script("Object.defineProperty(window, 'indexedDB', { configurable: true, value: undefined });")
        u.goto(BASE + "/flip", wait_until="load")
        u.wait_for_function("() => window.__skriblBoot && window.__skriblBoot.flip", timeout=20000)
        u.wait_for_timeout(1500)
        u.set_input_files("#imageInput", files=[{"name": "sky.jpg", "mimeType": "image/jpeg", "buffer": BLUE}])
        u.wait_for_function("() => !!bgImage && !flipMediaBusy()", timeout=12000)
        u.wait_for_timeout(2200)
        blue, said = u.evaluate(STATE)["photo"], u.evaluate(COPY)
        u.close()
        t = Tab(ctx)
        now, card = t.ask(STATE), t.ask("() => !!pendingPhotoMeta || !!pendingMusicMeta")
        t.line(60)
        copy = t.ask(COPY)
        t.go()
        then = t.ask(STATE)
        check("a photo added in a visit with no store: the copy holds it itself and goes on naming the song and the paper; the next visit has"
              " all three, asks for nothing, and gives the photo a key of its own",
              said["data"] and said["photo"] == ["sky.jpg", None] and said["song"] == named["song"] and said["paper"] == named["paper"] and now == {**was, "photo": blue} and not card
              and not copy["data"] and bool(copy["photo"][1]) and copy["song"] == named["song"] and then == {**was, "photo": blue, "lines": 2},
              json.dumps({"named": named, "the copy that visit left": said, "the next": now, "a card asks": card, "its copy": copy, "and the one after": then}))
        end("11, a photo added", ctx, t)

    if row(12):
        UNDO = "() => { const a = [...document.querySelectorAll('.toast-action')].find(x => x.textContent.trim() === 'Undo'); a.click(); }"
        ctx = browser()
        t = Tab(ctx).photo(RED).song().line()
        t.refuse(get=["flip:"]).go()
        t.slow(put=["flip:", 2600])
        t.pg.set_input_files("#imageInput", files=[{"name": "image.jpg", "mimeType": "image/jpeg", "buffer": BLUE}])
        t.pg.set_input_files("#musicInput", files=[{"name": "loop.wav", "mimeType": "audio/wav", "buffer": SONG}])
        t.until("() => !!bgImage && !!musicData && !flipMediaBusy() && !!currentAudioBuffer")
        t.ask("() => newSkriblWithUndo()")
        t.pg.wait_for_timeout(4200)                   # New has been saved, and both writes have landed with nothing on the page
        t.slow()
        t.ask(UNDO)
        t.until("() => !!bgImage && !!musicData")
        t.line(60)
        was, copy, keys = t.ask(STATE), t.ask(COPY), t.ask(waits.FLIP_KEYS)
        t.refuse().go()
        now = t.ask(STATE)
        check("a photo and a song added again for ones the store would not give back, New pressed before they had landed, and its Undo:"
              " the copy names the ones that were added, and opened again they are what is there",
              all(k in keys for k in ("flip:photo:" + str(copy["photo"][1]), "flip:music:" + str(copy["song"][1]))) and now == was and was["lines"] == 2,
              json.dumps({"the copy": copy, "in the store": keys, "left": was, "opened again": now}))
        end(12, ctx, t)

    if row(13):
        UNDO = "() => { const a = [...document.querySelectorAll('.toast-action')].find(x => x.textContent.trim() === 'Undo'); a.click(); }"
        for how, away, back in (("Clear all pages and Undo clear", "() => clearAllPages()", "() => restoreClear()"), ("New and its Undo", "() => newSkriblWithUndo()", UNDO)):
            ctx = browser()
            t = Tab(ctx).paper().tune().line()
            was, tune, puts = t.ask(STATE), t.ask(TUNE), len(t.ask(PUTS))
            t.refuse(put=["flip:"])
            t.ask(away)
            t.pg.wait_for_timeout(5800)               # (the empty flip has been saved, and what nobody holds has gone)
            t.ask(back)
            t.until("() => !!(SkriblWrapPaper.keep() || {}).fresh")
            t.kept()
            said, more = t.ask(PILL), len(t.ask(PUTS)) - puts
            t.refuse().go()
            t.pg.wait_for_timeout(300)
            now = t.ask(STATE)
            check(f"a paper with a gift tune, through {how}, the store taking nothing: it is the one that is kept, nothing is written again, the"
                  " pill says Saved, and opened again it is there with its tune",
                  now == was and t.ask(TUNE) == tune and bool(tune) and more == 0 and said == "Saved",
                  json.dumps({"kept": was, "opened again": now, "its tune": [tune, t.ask(TUNE)], "written meanwhile": more, "the pill": said}))
            end("13, " + how, ctx, t)

    if row(14):
        ctx = browser()
        t = Tab(ctx).photo(RED).line()
        t.ask(OLDEN, [K])
        old = t.ask("() => SkriblDraftStore.get('flip:draft').then(r => JSON.stringify(r).length)")
        t.ask("(n) => localStorage.setItem('__room', String(n))", old + 60000)
        t.go()
        t.pg.wait_for_timeout(3600)                   # (a key of its own was tried for it, and there is no room)
        t.ask("() => removeBgImage()")
        t.ask("() => newSkriblWithUndo()")
        t.kept()
        t.pg.set_input_files("#imageInput", files=[{"name": "sky.jpg", "mimeType": "image/jpeg", "buffer": BLUE}])
        t.until("() => !!bgImage && !flipMediaBusy()")
        blue = t.ask(STATE)["photo"]
        first = t.ask(waits.FLIP_KEYS)
        took = t.until("() => _mediaSpillState === 'durable'", 14000)
        t.kept()
        keys, said = t.ask(waits.FLIP_KEYS), t.ask(PILL)
        t.go()
        now = t.ask(STATE)
        check("room for one photo, and the old record in it, named by nothing any more: it goes, and the new photo is taken with nothing done;"
              " opened again it is there", "flip:draft" in first and took and "flip:draft" not in keys and len(keys) == 1 and said in ("Saved", "") and now["photo"] == blue,
              json.dumps({"in the store at first": first, "then": keys, "it was taken": took, "the pill": said, "opened again": now["photo"] == blue}))
        end(14, ctx, t)
        ctx = browser()
        pg, errs = ctx.new_page(), []
        pg.on("pageerror", lambda e: errs.append(str(e)[:160]))
        pg.set_viewport_size({"width": 1100, "height": 860})
        pad(pg)
        pg.evaluate("(u) => fetch(u).then(r => r.blob()).then(blob => SkriblDraftStore.put('pad:photo', { blob, name: 'old.jpg', type: 'image/jpeg', savedAt: 1 }))", "data:image/jpeg;base64," + base64.b64encode(RED).decode())
        pg.evaluate("(n) => localStorage.setItem('__room', String(n))", max(len(RED), len(BLUE)) + 60000)
        pad(pg)
        pg.set_input_files("#photoInput", files=[{"name": "sky.jpg", "mimeType": "image/jpeg", "buffer": BLUE}])
        try:
            pg.wait_for_function("() => mediaDraft.photo === 'durable'", timeout=15000)
        except Exception:  # noqa: BLE001 -- the row says what is there
            pass
        pg.wait_for_timeout(600)
        keys, state = pg.evaluate("() => SkriblDraftStore.keys().then(ks => ks.filter(k => /^pad:/.test(k)).sort())"), pg.evaluate("() => mediaDraft.photo")
        check("...and in the Pad, an old photo of its own from before there were keys, named by nothing: it goes, and the new one is taken with"
              " nothing done", state == "durable" and "pad:photo" not in keys and len(keys) == 1 and not errs, json.dumps({"in the store": keys, "the photo": state, "errors": errs[:2]}))
        ctx.close()

    if row(15):
        ASKS = """() => { const S = window.SkriblDraftStore; if (S.__asks) return; S.__asks = []; const get = S.get; S.get = function (k) { S.__asks.push(String(k).split(':')[1]); return get.apply(S, arguments); }; }"""
        AMBER = "() => { const p = document.getElementById('autosaveStatus'); return !!p && !p.hidden && p.classList.contains('partial'); }"
        # THE STORE REFUSES AS FLIP OPENS, and answers a little later. Nobody does anything.
        ctx = browser()
        t = Tab(ctx).photo().song().paper().line()
        t.pg.wait_for_timeout(600)
        was, named, keys = t.ask(STATE), t.ask(COPY), t.ask(waits.FLIP_KEYS)
        t.refuse(get=["flip:"]).go()
        first = [t.ask(STATE), t.ask(PILL), t.ask(AMBER)]
        t.pg.wait_for_timeout(1200)          # (past the visit's own first save)
        t.refuse()
        came = t.until("() => !!bgImage && !!musicData && !pendingPhotoMeta && !pendingMusicMeta && !flipWrap.owed() && !flipWrap.seeking()", 14000)
        quiet = t.until("() => !(" + AMBER + ")()", 6000)
        now = t.ask(STATE)
        t.line(60)
        t.pg.wait_for_timeout(500)
        check("the store refuses a flip's photo, its song and its paper as it opens: the pill says so; and once it answers they are back by themselves, the pill amber no"
              " longer, nothing written again and every key as it was", first[0]["photo"] is None and first[0]["song"] is None and first[1:] == ["Media missing", True] and came and quiet
              and now == was and t.ask(waits.FLIP_KEYS) == keys and t.ask(COPY)["photo"] == named["photo"] and t.ask(COPY)["song"] == named["song"],
              json.dumps({"as it opened": first, "back by itself": came, "the pill": quiet, "the same": now == was, "keys": [keys, t.ask(waits.FLIP_KEYS)]}))
        end("15, refused", ctx, t)

        # THE PAPER ALONE, which nothing on the page shows: said, and back by itself, and then said no longer.
        ctx = browser()
        t = Tab(ctx).paper().line()
        t.pg.wait_for_timeout(500)
        was = t.ask(STATE)
        t.refuse(get=["flip:wrap"]).go()
        first = [t.ask(STATE)["paper"], t.ask(PILL), t.ask(AMBER)]
        t.pg.wait_for_timeout(1200)
        t.refuse()
        came = t.until("() => !flipWrap.owed() && !flipWrap.seeking()", 14000)
        quiet = t.until("() => !(" + AMBER + ")()", 3000)
        check("...its wrapping paper alone: said, back by itself, and then said no longer", first[0] is None and first[1] in ("Media missing", "Saved without media") and first[2] and came and quiet and t.ask(STATE) == was, json.dumps([first, came, quiet, t.ask(PILL)]))
        end("15, the paper alone", ctx, t)

        # NOT WITH THE PEN DOWN: the line first, and the photo as it lifts.
        ctx = browser()
        t = Tab(ctx).photo().line()
        t.refuse(get=["flip:"]).go()
        own = t.ask("""() => { _again.afresh(); _again.n = 3; flipMissing(); const spent = _again.n;
          flipDocGen++; flipMissing(); const next = _again.n; flipDocGen--; flipMissing(); return [spent, next]; }""")
        check("...its three askings spent it is asked by itself no more, and another flip on the pages has its own three", own == [3, 1], json.dumps(own))
        t.ask("() => { _again.afresh(); _again.at = performance.now(); }")
        bx = t.pg.locator("#pad").bounding_box()
        t.pg.mouse.move(bx["x"] + 60, bx["y"] + 90)
        t.pg.mouse.down()
        t.pg.mouse.move(bx["x"] + 66, bx["y"] + 92)
        t.refuse()
        t.ask("() => { _again.at = performance.now(); flipMissing(); }")
        for i in range(30):
            t.pg.mouse.move(bx["x"] + 60 + i * 4, bx["y"] + 90 + i % 3 * 2)
            t.pg.wait_for_timeout(90)
        down = t.ask("() => [drawing, !!bgImage, _again.n]")
        t.pg.mouse.up()
        came = t.until("() => !!bgImage && !pendingPhotoMeta", 6000)
        check("...not with the pen down: the line first, and the photo as it lifts", down == [True, False, 1] and came, json.dumps([down, came]))
        end("15, the pen down", ctx, t)

        # THE STORE THAT HAS NONE is not asked again by itself; looked at again, it is asked once more.
        ctx = browser()
        t = Tab(ctx).photo().line()
        t.ask("() => { flipSlot.write = () => {}; return SkriblDraftStore.keys().then(ks => Promise.all(ks.filter(k => /^flip:photo/.test(k)).map(k => SkriblDraftStore.del(k)))); }")
        t.go()
        t.ask(ASKS)
        t.pg.wait_for_timeout(3000)
        t.line(40)
        alone = t.ask("() => SkriblDraftStore.__asks.filter(a => a === 'photo').length")
        t.ask("() => { document.dispatchEvent(new Event('visibilitychange')); }")
        t.pg.wait_for_timeout(500)
        looked = t.ask("() => SkriblDraftStore.__asks.filter(a => a === 'photo').length")
        check("...a store that has answered that it has none is not asked again by itself, and once more as the page is looked at", [alone, looked] == [0, 1] and t.ask(PILL) in ("Media missing", "Saved without media"),
              json.dumps([alone, looked, t.ask(PILL)]))
        end("15, there is none", ctx, t)

        # AN OLDER TAB LOOKED AT DOES NOT MAKE ITS FLIP THE NEWEST.
        ctx = browser()
        t = Tab(ctx).photo().line()
        t.refuse(get=["flip:"]).go()
        t.ask("() => { _again.afresh(); _again.n = 3; _again.at = performance.now(); }")
        t.pg.wait_for_timeout(1500)
        t.refuse()
        two = Tab(ctx)
        two.line(60)
        SLOT = "(k) => [JSON.parse(localStorage.getItem(k)).savedAt, Object.keys(localStorage).filter(x => x.indexOf(k + ':waiting:') === 0).length]"
        before = t.ask(SLOT, K)
        t.ask("() => { document.dispatchEvent(new Event('visibilitychange')); }")
        t.pg.wait_for_timeout(2400)
        after = t.ask(SLOT, K)
        check("...and an older tab whose photo has not come back, looked at after another has drawn on, sets nothing aside: the newest stays the newest", before == after and before[1] == 0, json.dumps([before, after]))
        # ...as somebody goes to see about it, in the newest one.
        two.refuse(get=["flip:"]).go()
        two.ask("() => { _again.afresh(); _again.n = 3; _again.at = performance.now(); }")
        gone = two.ask("() => !!bgImage")
        two.refuse()
        two.ask("() => { document.dispatchEvent(new CustomEvent('skribl:opened')); }")
        check("...a drawer opened to see about it asks at once", gone is False and two.until("() => !!bgImage && !pendingPhotoMeta", 4000), json.dumps(gone))
        end("15, two tabs", ctx, t, two)

    if row(16):
        # So many points of ordinary strokes, laid on the page as if drawn.
        LONG = """(n) => { let s = 7; const r = () => (s = (s * 16807) % 2147483647) / 2147483647, P = [], G = []; let t = 0;
          while (P.length < n) { const k = Math.min(n - P.length, 30 + Math.floor(r() * 90)); let x = r() * 300, y = r() * 300; G.push(k);
            for (let i = 0; i < k; i++) { x += r() * 6 - 3; y += r() * 6 - 3; t += 9; const p = { x: x, y: y, t: t, size: 4, color: '#7c5cff' }; if (!i) p.start = true; P.push(p); } t += 300; }
          return [P, G]; }"""
        LAY = {"pad": "(n) => { [strokes, strokeGroups] = (" + LONG + ")(n); draftRev++; writeAutosave(); }",
               "flip": "(n) => { [frames[0].strokes, frames[0].strokeGroups] = (" + LONG + ")(n); _flipDirty = true; saveNow(); }"}
        KEY = {"pad": PAD, "flip": K}
        PACKED = "(k) => { const d = JSON.parse(localStorage.getItem(k)); return !!(d.packed || (d.frames || []).some(f => f.packed)); }"
        THERE = {"pad": "() => [strokes.length, Math.round(strokes.reduce((a, p) => a + p.x + p.y + p.t, 0))]",
                 "flip": "() => [frames[0].strokes.length, Math.round(frames[0].strokes.reduce((a, p) => a + p.x + p.y + p.t, 0))]"}
        SAID = "() => [...document.querySelectorAll('.toast, #flipChip')].filter(e => !e.hidden && (e.classList.contains('show') || getComputedStyle(e).opacity > .5)).map(e => e.textContent)"
        WAITING = "(k) => Object.keys(localStorage).filter(x => x.indexOf(k + ':waiting:') === 0).length"
        for which in ("pad", "flip"):
            ctx = browser()
            pg, errs = ctx.new_page(), []
            pg.on("pageerror", lambda e: errs.append(str(e)[:160]))
            pg.set_viewport_size({"width": 1100, "height": 860})

            def there(*missing):
                pg.unroute_all(behavior="ignoreErrors")
                for f in missing:
                    pg.route("**/" + f + "*", lambda r: r.abort())
                pg.goto(BASE + {"pad": "/skribl-pad", "flip": "/flip"}[which], wait_until="load")
                pg.wait_for_function("() => typeof " + {"pad": "writeAutosave", "flip": "saveNow"}[which] + " === 'function' && !!window.SkriblSavedDrafts", timeout=20000)
                pg.wait_for_timeout(700)
            there()
            most = pg.evaluate("() => SkriblPointPack.FROM")
            pg.evaluate(LAY[which], most - 1)
            under = pg.evaluate(PACKED, KEY[which])
            pg.evaluate(LAY[which], most)
            over, was = pg.evaluate(PACKED, KEY[which]), pg.evaluate(THERE[which])
            there()
            back = pg.evaluate(THERE[which])
            check(f"{which}: a drawing of {most} points is kept packed, and one a point shorter as it always was; opened again it is the same, point for point", most == 4000 and under is False and over is True
                  and back[0] == was[0] == most and abs(back[1] - was[1]) < most / 50, json.dumps([most, under, over, was, back]))
            there("pointpack.js")
            none, said, kept = pg.evaluate(THERE[which])[0], pg.evaluate(SAID), pg.evaluate(PACKED, KEY[which])
            pg.unroute_all(behavior="ignoreErrors")
            pg.locator(".toast-action", has_text="Try again").first.click()
            pg.wait_for_function("() => typeof SkriblPointPack === 'object'", timeout=20000)
            pg.wait_for_timeout(900)
            again = pg.evaluate(THERE[which])
            check("...what unpacks it does not come, one visit: it says that the drawing is safe and could not be opened, and Try again opens it", none == 0 and kept is True and len(said) == 1
                  and "is safe. It couldn\u2019t be opened just now." in said[0] and again == back, json.dumps([none, said, kept, again]))
            there("pointpack.js")
            sel = {"pad": "#canvas", "flip": "#pad"}[which]
            bx = pg.locator(sel).bounding_box()
            pg.mouse.move(bx["x"] + 90, bx["y"] + 90)
            pg.mouse.down()
            for k in range(14):
                pg.mouse.move(bx["x"] + 90 + k * 6, bx["y"] + 90 + k % 4 * 3)
            pg.mouse.up()
            pg.wait_for_timeout(1900)
            waits_ = pg.evaluate(WAITING, KEY[which])
            there()
            new = pg.evaluate(THERE[which])[0]
            asked = pg.evaluate("() => [...document.querySelectorAll('.othertab')].filter(b => !b.hidden).length")
            pg.locator(".othertab:not([hidden]) .othertab-open").first.click()
            pg.wait_for_timeout(1800)
            opened = pg.evaluate(THERE[which])
            check("...drawn on that visit, it waits, and is offered at the next: the new line and the long drawing are both there", waits_ == 1 and 0 < new < 60 and asked == 1 and opened == back, json.dumps([waits_, new, asked, opened]))
            check(f"row 16, {which}: no page errors", not errs, str(errs[:3]))
            ctx.close()
    b.close()

bad = [r for r in results if not r[0]]
print(f"\n{len(results) - len(bad)}/{len(results)} passed" + ("" if not bad else "  FAILURES: " + "; ".join(r[1] for r in bad)))
sys.exit(1 if bad else 0)
