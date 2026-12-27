#!/usr/bin/env python3
"""A late answer from this browser's own store never costs a flip its photo.

A flip's photo, its song and its wrapping paper are kept in the browser's store
(IndexedDB) and asked for once, as the flip opens. A phone's store can answer
late, or refuse. FOUND DEC 26, READING THE PAD'S OWN MEND AGAIN, and made to
happen on main first: one refusal, and the next line drawn deleted them. The
save found no photo on the page, took the flip for one that has none, wrote a
copy that no longer said they were kept, and took them out of the store, under
a pill saying "Media missing". Now what the store still owes a flip is still
the flip's (flip.js storeOwes), until it is back or given up.

  1. late, and drawn on: opened again, the photo and the song are back.
  2. a photo alone: late, a line drawn and undone: still a flip.
  3. a wrapping paper alone, late: said (amber), and back.
  4. a song added while the photo has not come back: both are back; and where
     the store cannot be read at all, nothing is written over what it holds.
  5. given up (the pill's x): then the bytes do go. New, and its Undo: they do not.
  6. "Open it" does not file the flip in Drafts without its photo.
  7. a photo the store would not TAKE is on the page, whole: that one is filed.

The Pad keeps each file under a key of its own and deletes nothing
(verify_ownbytes); the Studio's copy, for both editors, is verify_studio 26.
LATESTORE_ONLY=<n>[,<m>] runs those rows (calibration).
"""
import base64
import io
import json
import math
import os
import struct
import sys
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
    print("No assertions were executed. This is NOT evidence that a late store costs nothing.")
    raise SystemExit(77)

results = []
check = make_check(results, with_detail=True)
ONLY = {x.strip() for x in os.environ.get("LATESTORE_ONLY", "").split(",") if x.strip()}
row = lambda n: not ONLY or str(n) in ONLY  # noqa: E731

# The store made to refuse, by verb and by the start of a key, from before the page's own code runs.
GATE = """(() => { const no = (verb, key) => { try { return ((JSON.parse(localStorage.getItem('__refuse') || '{}'))[verb] || []).some(p => String(key).indexOf(p) === 0); } catch (e) { return false; } };
  let s; Object.defineProperty(window, 'SkriblDraftStore', { configurable: true, get() { return s; },
    set(v) { if (v && v.put && !v.__gated) { ['put', 'get'].forEach(verb => { const f = v[verb];
        v[verb] = function (key) { return no(verb, key) ? Promise.reject(new Error('refused by the row')) : f.apply(this, arguments); }; }); v.__gated = true; } s = v; } }); })()"""
STATE = """() => ({ photo: !!bgImage, song: !!musicData, paper: ((k) => (k && k.fresh && k.fresh.picture ? k.fresh.picture.length : null))(SkriblWrapPaper.keep()),
  lines: frames.reduce((n, f) => n + f.strokeGroups.length, 0), asked: [!!(pendingPhotoMeta && !bgImage), !!(pendingMusicMeta && !musicData)] })"""
PILL = "() => { const p = document.getElementById('autosaveStatus'), t = document.getElementById('autosaveStatusText'); return p && !p.hidden ? t.textContent.trim() : ''; }"
KEPT = "() => !_flipDirty && _mediaSpillState !== 'saving'"
KEYS = "() => SkriblDraftStore.keys().then(ks => ks.filter(k => String(k).indexOf('flip:') === 0).sort())"


def png():
    out = io.BytesIO()
    Image.new("RGB", (320, 240), (220, 40, 40)).save(out, "PNG")
    return out.getvalue()


def wav(seconds=0.6, rate=8000):
    out = io.BytesIO()
    with wave.open(out, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(b"".join(struct.pack("<h", int(9000 * math.sin(i / 6))) for i in range(int(rate * seconds))))
    return out.getvalue()


PNG, WAV = png(), wav()
with sync_playwright() as p:
    b = p.chromium.launch()

    def until(pg, ask, timeout=9000):
        try:
            pg.wait_for_function(ask, timeout=timeout)
            return True
        except Exception:  # noqa: BLE001 -- the row says what is there
            return False

    class Flip:
        def __init__(self):
            self.ctx = b.new_context(viewport={"width": 1100, "height": 860})
            self.ctx.add_init_script(GATE)
            self.pg, self.errs = self.ctx.new_page(), []
            self.pg.on("pageerror", lambda e: self.errs.append(str(e)[:160]))
            self.go()

        def go(self):
            self.pg.goto(BASE + "/flip", wait_until="load")
            until(self.pg, "() => window.__skriblBoot && window.__skriblBoot.flip && !!window.SkriblSavedDrafts && !!window.SkriblDraftStore", 20000)
            self.pg.evaluate("() => { if (window.SkriblHints) SkriblHints.hide(); }")

        def refuse(self, **verbs):
            self.pg.evaluate("(v) => localStorage.setItem('__refuse', JSON.stringify(v))", verbs)

        def photo(self):
            self.pg.set_input_files("#imageInput", files=[{"name": "hill.png", "mimeType": "image/png", "buffer": PNG}])
            until(self.pg, "() => !!bgImage && !flipMediaBusy()")
            return self.kept()

        def song(self, name="song.wav"):
            self.pg.set_input_files("#musicInput", files=[{"name": name, "mimeType": "audio/wav", "buffer": WAV}])
            until(self.pg, "() => !!musicData && !flipMediaBusy() && !pendingMusicMeta")
            return self.kept()

        def paper(self):
            self.pg.evaluate("""(u) => Promise.resolve(SkriblWrapPaper.fresh({ picture: u, drawing: { version: 2, frames: [{ strokes: [] }] } })).then(() => scheduleSave())""",
                             "data:image/png;base64," + base64.b64encode(PNG).decode())
            until(self.pg, "() => { const k = SkriblWrapPaper.keep(); return !!(k && k.fresh); }")
            return self.kept()

        def line(self, dy=0):
            bx = self.pg.locator("#pad").bounding_box()
            x, y = bx["x"] + bx["width"] * 0.3, bx["y"] + bx["height"] * 0.4 + dy
            self.pg.mouse.move(x, y)
            self.pg.mouse.down()
            for k in range(12):
                self.pg.mouse.move(x + k * 6, y + (k % 3) * 3)
            self.pg.mouse.up()
            return self.kept()

        def kept(self):
            self.pg.wait_for_timeout(150)
            until(self.pg, KEPT, 14000)
            self.pg.wait_for_timeout(250)
            return self

        def late(self, *keys):
            """Opened again with the store refusing to hand these back; what is not back is asked for, or said."""
            self.refuse(get=list(keys))
            self.go()
            until(self.pg, "() => !_mediaFetchPending")
            self.pg.wait_for_timeout(300)
            return self

        def again(self):
            """The store answers, and the flip is opened again."""
            self.refuse()
            self.go()
            until(self.pg, "() => !_mediaFetchPending")
            self.pg.wait_for_timeout(500)
            return self.state()

        def state(self):
            return self.pg.evaluate(STATE)

        def done(self, n):
            check(f"row {n}: no page errors", not self.errs, str(self.errs[:3]))
            self.ctx.close()

    BOTH = {"photo": True, "song": True, "paper": None, "lines": 2, "asked": [False, False]}
    if row(1):
        f = Flip().photo().song().line()
        f.late("flip:")
        seen, said = f.state(), f.pg.evaluate(PILL)
        f.line(60)
        said2, keys = f.pg.evaluate(PILL), f.pg.evaluate(KEYS)
        got = f.again()
        check("the store refuses a flip's photo and song as it opens, and a line is drawn: they are still in the store, and opened again they"
              " are back with both lines", seen["photo"] is False and seen["song"] is False and seen["asked"] == [True, True]
              and sorted(k.rsplit(":", 1)[0] for k in keys) == ["flip:music", "flip:photo"] and got == BOTH, json.dumps({"as it opened": seen, "pill": [said, said2], "store": keys, "opened again": got}))
        check("...and the pill says so the while: Media missing, as it opened and after the line", [said, said2] == ["Media missing"] * 2, json.dumps([said, said2]))
        f.done(1)

    if row(2):
        f = Flip().photo()
        f.late("flip:")
        f.line()
        f.pg.evaluate("() => document.getElementById('undo').click()")
        f.kept()
        got = f.again()
        check("a photo alone, late, and a line drawn and undone: that is not an empty flip, and the photo is back",
              got["photo"] is True and got["lines"] == 0 and got["asked"] == [False, False], json.dumps(got))
        f.done(2)

    if row(3):
        f = Flip().paper().line()
        was = f.state()["paper"]
        f.late("flip:")
        first = f.pg.evaluate(PILL)
        copy = f.pg.evaluate("() => { const d = shownNow(); return [!!d.mediaInIdb, !!d.mediaOmitted]; }")
        f.line(60)
        seen, said = f.state(), f.pg.evaluate(PILL)
        got = f.again()
        check("a wrapping paper alone, late, and a line drawn: the pill does not say Saved, and opened again the paper is back",
              bool(was) and seen["paper"] is None and first == said == "Saved without media" and got["paper"] == was and got["lines"] == 2
              and copy == [True, True], json.dumps({"kept": was, "meanwhile": seen, "pill": said, "a copy that waits": copy, "opened again": got}))
        f.done(3)

    if row(4):
        f = Flip().photo().line()
        f.late("flip:")
        f.refuse()                    # the store answers from here
        f.song()
        got = f.again()
        check("a song added while the photo has not come back: the photo is carried into what is written, and both are back",
              got["photo"] and got["song"] and got["asked"] == [False, False], json.dumps(got))
        f.done("4")
        f = Flip().photo().line()
        f.late("flip:")               # ...and goes on refusing to be read
        f.song()
        said = f.pg.evaluate(PILL)
        got = f.again()
        check("...and where the store cannot be read at all, nothing is written over the photo it holds: said, and both are back once it can be",
              said == "Media missing" and got["photo"] and got["song"] and got["asked"] == [False, False], json.dumps({"pill": said, "opened again": got}))
        f.done("4, unread")
        f = Flip().paper().line()
        was = f.state()["paper"]
        f.late("flip:")
        f.refuse()
        f.photo()
        got = f.again()
        check("...a photo added while the wrapping paper has not come back: the paper is carried too, and both are back",
              bool(was) and got["photo"] and got["paper"] == was, json.dumps({"kept": was, "opened again": got}))
        f.done("4, a paper")
        # A FLIP LAST SAVED BY THE CODE BEFORE ITS FILES HAD KEYS (Dec 26): the whole of it under one key for every flip, its
        # photo and (before Nov 5) its song in it as text; and its copy names them by their names alone.
        f = Flip().song().line()
        f.pg.evaluate("""() => { const S = SkriblDraftStore, K = 'skribl_flip_autosave_v1', whole = serializeFlip({ recipes: true }), lite = JSON.parse(localStorage.getItem(K));
          delete lite.musicMeta.id; flipSlot.write = () => {};   // (this page writes no more: as it goes it would say the song's key again)
         
          return S.put('flip:draft', { json: JSON.stringify(whole), savedAt: Date.now() }).then(() => S.keys()).then(ks => Promise.all(ks.filter(k => /^flip:music:/.test(k)).map(k => S.del(k))))
            .then(() => localStorage.setItem(K, JSON.stringify(lite))); }""")
        f.late("flip:")
        f.refuse()
        f.photo()
        got = f.again()
        check("...and a song kept the old way, in the draft's own text: carried, and both are back", got["photo"] and got["song"], json.dumps(got))
        f.done("4, an old song")

    if row(5):
        f = Flip().photo().line()
        f.late("flip:")
        f.pg.click("#autosaveStatusDismiss")
        f.pg.wait_for_timeout(300)
        f.kept()
        keys = waits.flip_let_go(f.pg)
        got = f.again()
        check("given up with the pill's x, the photo is let go: nothing of it is left in the store, and it is not asked for again",
              keys == [] and got["photo"] is False and got["asked"] == [False, False] and got["lines"] == 1, json.dumps({"store": keys, "opened again": got}))
        f.done(5)

    if row(5):
        f = Flip().photo().line()
        f.late("flip:")
        f.pg.evaluate("() => newSkriblWithUndo()")
        f.kept()
        blank = f.state()
        at = f.pg.evaluate("() => { const a = [...document.querySelectorAll('button')].find(x => x.textContent.trim() === 'Undo' && x.id !== 'undo' && x.getClientRects().length); if (!a) return null; a.click(); return 'Undo'; }")
        f.kept()
        back = f.state()
        got = f.again()
        check("New while the photo has not come back, its save gone by, and New's Undo: the flip is back, its photo asked for as it was, and opened again it is there",
              blank["lines"] == 0 and blank["asked"] == [False, False] and at == "Undo" and back["lines"] == 1 and back["asked"] == [True, False]
              and got["photo"] and got["lines"] == 1 and got["asked"] == [False, False], json.dumps({"after New": blank, "after Undo": back, "opened again": got}))
        f.done("5, New")
        f = Flip().paper().line()
        was = f.state()["paper"]
        f.late("flip:")
        f.pg.evaluate("() => clearAllPages()")
        f.kept()
        f.pg.evaluate("() => restoreClear()")
        f.kept()
        got = f.again()
        check("...Clear all pages and Undo clear, while the wrapping paper has not come back: the same", bool(was) and got["paper"] == was and got["lines"] == 1, json.dumps(got))
        f.done("5, Clear")

    if row(6):
        f = Flip().photo().line()
        f.late("flip:")
        did = f.pg.evaluate("() => SkriblSavedDrafts.keepShown().then(ok => SkriblSavedDrafts.list().then(l => [ok, l.length]))")
        copy = f.pg.evaluate("() => { const d = shownNow(); return [!!d.mediaInIdb, !!d.mediaOmitted, !!(d.photo && d.photo.name)]; }")
        got = f.again()
        now = f.pg.evaluate("""() => SkriblSavedDrafts.keepShown().then(ok => SkriblSavedDrafts.list().then(l => SkriblDraftStore.get('saved:' + l[0].id)
          .then(r => [ok, l.length, String(r.payload.bgImage || '').slice(0, 10)])))""")
        check("\"Open it\" does not file a flip in Drafts without its photo: it is told no, nothing is filed, and the copy that waits says where the"
              " photo is; back, it is filed with it", did == [False, 0] and copy == [True, True, True] and got["photo"] and now == [True, 1, "data:image"],
              json.dumps({"while late": did, "the copy": copy, "back": now}))
        f.done(6)

    if row(6):
        f = Flip().paper().line()
        f.late("flip:")
        f.pg.evaluate("""() => { const d = serializeFlip({ recipes: true }); d.title = 'Another'; delete d.takes; delete d.wrap; d.frames[0].strokes.forEach(q => { q.y += 60; }); return SkriblSavedDrafts.keep('flip', 'Another', d); }""")
        did = f.pg.evaluate("() => SkriblSavedDrafts.list().then(l => l[0].id)")
        said = []
        for there in (False, True):
            # (refused first; then it answers, and has none: the flip's own record is gone from it)
            if there:
                f.refuse()
                f.pg.evaluate("() => { window.addEventListener('pagehide', (e) => e.stopImmediatePropagation(), true); return SkriblDraftStore.keys().then(ks => Promise.all(ks.filter(k => /^flip:wrap:/.test(k)).map(k => SkriblDraftStore.del(k)))); }")
            f.pg.goto(BASE + "/flip?draft=" + did, wait_until="load")
            if not until(f.pg, "() => { const q = document.querySelector('.sdrafts-ask'); return !!q && !q.hidden; }"):
                said.append("not asked: that draft is on the canvas already")
                continue
            f.pg.evaluate("() => { if (window.SkriblHints) SkriblHints.hide(); }")
            f.pg.click(".sdrafts-ask .othertab-open")
            until(f.pg, "() => { const q = document.querySelector('.sdrafts-ask'); return q.hidden || /Nothing was replaced/.test(q.textContent); }", 9000)
            said.append(f.pg.evaluate("() => { const q = document.querySelector('.sdrafts-ask'); return q.hidden ? 'opened' : q.querySelector('.othertab-words').textContent; }"))
        check("a draft opened over a flip whose wrapping paper has not come back: not while it may still come, nothing replaced and the line says so;"
              " once the store has answered that it has none, it opens", said == ["Your wrapping paper is still loading. Nothing was replaced.", "opened"], json.dumps(said))
        f.done("6, a draft over it")

    if row(7):
        f = Flip()
        f.refuse(put=["flip:"])
        f.photo().line()
        said = f.pg.evaluate(PILL)
        now = f.pg.evaluate("""() => Promise.race([SkriblSavedDrafts.keepShown(), new Promise(r => setTimeout(() => r('not told'), 3000))])
          .then(ok => SkriblSavedDrafts.list().then(l => l.length ? SkriblDraftStore.get('saved:' + l[0].id).then(r => [ok, String(r.payload.bgImage || '').slice(0, 10)]) : [ok, null]))""")
        check("a photo the store would not take is on the page all the same, whole: that is not late, and the flip is filed with it",
              said == "Saved without media" and now == [True, "data:image"], json.dumps({"pill": said, "filed": now}))
        f.done(7)
    b.close()

bad = [r for r in results if not r[0]]
print(f"\n{len(results) - len(bad)}/{len(results)} passed" + ("" if not bad else "  FAILURES: " + "; ".join(r[1] for r in bad)))
sys.exit(1 if bad else 0)
