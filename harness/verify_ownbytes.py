"""Each drawing's own bytes: two tabs, two photos, and neither comes back over the other's.

The developer audit of Dec 24, its fifth: "a drawing can come back over another
tab's photo". The Pad kept one photo, one song and one wrap's paper in the
store for every tab ('pad:photo', 'pad:music', 'pad:wrap'), and a restore took
whichever was there when its name matched, as a phone's photos' names do. Tab
A draws on a photo; tab B adds another; A's drawing, opened again, came back
over B's photo when the two had one name, and with none when they had two.

Now a file's bytes go under a key of their own, which the drawing's copy names
(editor_draft.js, EACH FILE'S OWN KEY; lib/othertab.js bytes()). Driven through
the real Pad, two tabs of one browser, real files on the real inputs:

  1. THE AUDIT'S STEPS: two tabs, two photos of one name. The newest opens
     over its own photo, and "Open it" brings the other drawing back over ITS
     own. The same with two names, where it came back with none.
  2. A SONG EACH, of one name: the other drawing comes back with its own.
  3. A WRAP'S PAPER EACH: the other drawing comes back wrapped in its own.
  4. KEEP FOR LATER files a waiting drawing WITH its photo, now that the bytes
     are its own (the audit's sixth left it waiting until this), and a draft
     opened from there has it.
  5. A COPY FROM BEFORE THIS (a file named and no key) still comes back, from
     the old one key; it is given a key of its own behind everything, with one
     write, and named from the next save; then the old one key goes. A copy
     that names its key comes back with no write at all (v294: a restore
     never writes a photo again).
  6. THE SWEEP'S RULE, asked of the module itself with a store made for it:
     what a copy names and what the page holds stay, always. What nothing
     names goes at once when no other tab is open; with one open, only what
     this page made and never wrote a copy naming, and what is a day old. The
     old one keys go only when asked, when no copy names a file without a key,
     and (with another tab open) when they are a day old. And if the copies
     cannot all be read, nothing goes.
  7. A FILE LET GO: a photo removed leaves a copy that names none, written
     first, with its bytes still there at that moment; then, with no other
     tab open, the sweep takes them. A photo picked and changed before the
     first save: the first one's key goes with the next sweep. AND ONE DRAWING
     OPEN IN TWO TABS: one removes the photo, and the other, which still shows
     it, still has it after a reload (its bytes were deleted under it).
  8. A HOLDER PUTS BACK WHAT IS MISSING: the bytes deleted under an open tab
     are written again after its next save, and a reload has the photo.
  9. A PICK THE EDITOR REFUSES CHANGES NOTHING (found mending the fifth: the
     Pad took a picked file for the drawing's before it had looked at it, so a
     file that was no picture, picked by mistake over a photo, was written
     over the photo's bytes, and a reload lost a photo that had never left the
     page). A text file and a picture that will not open, each picked over a
     photo; a text file picked over a song: the page holds what it held, the
     copy names the same key, and a reload has the photo and the song.

Flip keeps its photo and song another way (the whole drawing under one key)
and has the same fault: its rows come with its own mend.

OWNBYTES_PART=<n>[,<m>] runs those sections only (calibration).
"""
import json
import math
import os
import struct
import sys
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
ONLY = {int(x) for x in os.environ.get("OWNBYTES_PART", "").split(",") if x.strip().isdigit()}
# TWO FILES (the docstring): this one runs sections 1 to 9, verify_ownbytes2.py the edges, 10 on. A section asked
# for by number runs from either.
HALF = os.environ.get("OWNBYTES_HALF", "1")
part = lambda n: (n in ONLY) if ONLY else ((n >= 10) == (HALF == "2"))  # noqa: E731
KEY = "skribl_autosave_v1"
RED, BLUE = (220, 40, 40), (40, 60, 220)


def png(rgb, w=48, h=36):
    """A real PNG of one colour, so the photo path's validators see a real image and a row can say which it is."""
    raw = b"".join(b"\x00" + bytes(rgb) * w for _ in range(h))

    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))


def wav(seconds, hz=440, rate=8000):
    """A real WAV, its length saying which song it is."""
    n = int(seconds * rate)
    body = b"".join(struct.pack("<h", int(9000 * math.sin(2 * math.pi * hz * i / rate))) for i in range(n))
    return (b"RIFF" + struct.pack("<I", 36 + len(body)) + b"WAVEfmt " + struct.pack("<IHHIIHH", 16, 1, 1, rate, rate * 2, 2, 16)
            + b"data" + struct.pack("<I", len(body)) + body)


PHOTO_ON = "() => !!(photoBgImg && photoBgImg.style.display !== 'none' && photoBgImg._fileName && photoBgImg.getAttribute('src'))"
# Which photo is under the drawing: its own pixels, read off the picture the page shows.
PHOTO_RGB = """() => new Promise((done) => { const src = photoBgImg && photoBgImg.getAttribute('src'); if (!src) return done(null);
  const im = new Image(); im.onerror = () => done(null);
  im.onload = () => { const c = document.createElement('canvas'); c.width = c.height = 2; const x = c.getContext('2d');
    x.drawImage(im, 0, 0, 2, 2); done([...x.getImageData(0, 0, 1, 1).data].slice(0, 3)); };
  im.src = src; })"""
# What the browser keeps: the newest copy, each waiting copy, and the store's keys, with what each copy names.
STATE = """async (k) => { const named = (t) => { try { const d = JSON.parse(t); return { photo: d.photoMeta ? [d.photoMeta.name, d.photoMeta.id || null] : null,
      music: d.musicMeta ? [d.musicMeta.name, d.musicMeta.id || null] : null, wrap: d.wrap ? [!!(d.wrap.paper && d.wrap.paper.left), d.wrap.id || null] : null,
      points: (d.strokes || []).length || (d.packed ? -1 : 0) }; } catch (e) { return 'unreadable'; } };
  const slot = localStorage.getItem(k);
  const waiting = Object.keys(localStorage).filter(x => x.startsWith(k + ':waiting:')).sort().map(x => named(JSON.parse(localStorage.getItem(x)).data));
  const keys = (await window.SkriblDraftStore.keys()).filter(x => typeof x === 'string' && x.indexOf('pad:') === 0).sort();
  return { slot: slot ? named(slot) : null, waiting, keys }; }"""
# Every write the page asks of the store, from its first script on: the store is wrapped as it is defined.
SPY = """(() => { window.__puts = []; let s;
  Object.defineProperty(window, 'SkriblDraftStore', { configurable: true, get() { return s; },
    set(v) { if (v && v.put && !v.__spied) { const put = v.put; v.put = function (key) { window.__puts.push(String(key)); return put.apply(this, arguments); }; v.__spied = true; }
             s = v; } }); })()"""
BAR = "() => { const b = document.querySelector('.othertab'); return !!b && !b.hidden; }"
# The photo's bin, pressed as a person presses it: once to ask, once more to take the photo away.
BIN = "() => { const bin = document.getElementById('photoRemove'); bin.click(); bin.click(); }"
near = lambda got, want: bool(got) and all(abs(a - b) <= 12 for a, b in zip(got, want))  # noqa: E731


def until(pg, question, arg=None, timeout=10000):
    """Wait until the page says yes. False if it never does: the rows then say what is there, each by its own name,
    where a wait that raised would stop the suite at the first thing a broken build did not do."""
    try:
        pg.wait_for_function(question, arg=arg, timeout=timeout)
        return True
    except Exception:  # noqa: BLE001
        return False


def open_pad(ctx, url="/skribl-pad"):
    pg = ctx.new_page()
    pg.set_viewport_size({"width": 1100, "height": 860})
    pg.goto(BASE + url, wait_until="load")
    until(pg, "() => window.__skriblBoot && window.__skriblBoot.pad && !!window.SkriblDraftStore", timeout=20000)
    pg.evaluate("() => { if (window.SkriblHints) SkriblHints.hide(); }")
    return pg


def ink(pg, dx=0):
    bx = pg.locator("#canvas").bounding_box()
    x, y = bx["x"] + bx["width"] / 2 + dx, bx["y"] + bx["height"] / 2
    pg.mouse.move(x, y)
    pg.mouse.down()
    for k in range(14):
        pg.mouse.move(x + k * 6, y + (k % 5) * 5)
    pg.mouse.up()


def kept(pg):
    """The drawing as it stands is written, and its files' bytes are in the store: asked of the Pad by name."""
    until(pg, "() => draftIsDurable() && mediaDraft.photo !== 'saving' && mediaDraft.music !== 'saving'", timeout=20000)


def add_photo(pg, name, rgb):
    pg.set_input_files("#photoInput", {"name": name, "mimeType": "image/png", "buffer": png(rgb)})
    until(pg, PHOTO_ON, timeout=10000)


def add_song(pg, name, seconds):
    pg.set_input_files("#musicInput", {"name": name, "mimeType": "audio/wav", "buffer": wav(seconds)})
    until(pg, "() => !!(audioEl && audioEl._fileName) && Number.isFinite(audioDuration) && audioDuration > 0", timeout=15000)


def two_tabs(b, a_does, b_does, spy=False):
    """Two tabs of one browser, both opened blank; A draws and takes its file, then B. Both are closed; the context is handed back."""
    ctx = b.new_context()
    if spy:
        ctx.add_init_script(SPY)
    errs = []
    a, bb = open_pad(ctx), open_pad(ctx)
    for pg in (a, bb):
        pg.on("pageerror", lambda e: errs.append(str(e)[:160]))
    ink(a, -160); a_does(a); kept(a)
    ink(bb, 40); b_does(bb); kept(bb)
    state = bb.evaluate(STATE, KEY)
    a.close(); bb.close()
    return ctx, state, errs


def visit(ctx):
    """The next visit: the newest opens, and the other is offered once the roll call has had its answer."""
    t = open_pad(ctx)
    errs = []
    t.on("pageerror", lambda e: errs.append(str(e)[:160]))
    until(t, BAR, timeout=10000)
    return t, errs


def open_it(t):
    """Open it: this tab's drawing is kept in Drafts, the other becomes the newest, and the page loads again."""
    with t.expect_navigation(wait_until="load", timeout=30000):
        t.click(".othertab-open")
    until(t, "() => window.__skriblBoot && window.__skriblBoot.pad && !!window.SkriblDraftStore && !document.querySelector('.othertab:not([hidden])')",
                        timeout=20000)


# ---- THE EDGES (sections 10 on; verify_ownbytes2.py) ----------------------------------------------------------
SONG_ON = "() => !!(audioEl && audioEl._fileName) && Number.isFinite(audioDuration) && audioDuration > 0"
# A new paper, made as the Post sheet's New makes one, and the paper the Pad holds: its picture's own length says which.
NEW_PAPER = """(rgb) => { const c = document.createElement('canvas'); c.width = 96; c.height = 72; const g = c.getContext('2d');
  g.fillStyle = 'rgb(' + rgb.join(',') + ')'; g.fillRect(0, 0, 96, 72); for (let i = 0; i < rgb[0] % 7 + 3; i++) g.clearRect(i * 9, i * 5, 4, 4);
  const pic = c.toDataURL('image/png');
  return Promise.resolve(SkriblWrapPaper.fresh({ picture: pic, drawing: { version: 2, frames: [{ strokes: [] }] } }))
    .then(() => { scheduleAutosave(); return pic.length; }); }"""
PAPER_IS = "() => { const k = SkriblWrapPaper.keep(); return k && k.fresh && k.fresh.picture ? k.fresh.picture.length : null; }"
WRAP_NAMED = "(k) => { try { const d = JSON.parse(localStorage.getItem(k)); return (d && d.wrap && d.wrap.id) || null; } catch (e) { return null; } }"
PILL = "() => { const el = document.getElementById('autosaveStatus'), t = document.getElementById('autosaveStatusText'); return el ? { amber: el.classList.contains('partial') && !el.hidden, says: t ? t.textContent.trim() : '' } : null; }"
PAD_KEYS = "() => window.SkriblDraftStore.keys().then(ks => ks.filter(k => typeof k === 'string' && k.indexOf('pad:') === 0).sort())"
# The asking whether a held file's bytes are still there is spaced half a minute apart: this makes the next save's the next one.
ASK_NEXT = "() => { _bytesAskedAt = -1e12; }"
# THE STORE CAN BE MADE TO REFUSE, by verb and by the start of a key, as a full disk does or a store that will not
# answer: wrapped as it is defined, and told what to refuse in sessionStorage, so a refusal can be in place as a
# page opens.
GATES = """(() => { const read = () => { try { return JSON.parse(sessionStorage.getItem('__refuse') || '{}'); } catch (e) { return {}; } };
  window.__refuse = (o) => { sessionStorage.setItem('__refuse', JSON.stringify(o || {})); };
  const no = (verb, key) => (read()[verb] || []).some((p) => String(key).indexOf(p) === 0);
  const full = () => { const e = new Error('refused by the row'); e.name = 'QuotaExceededError'; return e; };
  // ...and `broken`: the store does not answer at all. Its own keys() then gives an empty list (lib/draftstore.js),
  // and everything else is refused as a store that timed out is.
  const dead = () => { const e = new Error("This browser's storage did not answer."); e.skriblTimeout = true; return e; };
  let s; Object.defineProperty(window, 'SkriblDraftStore', { configurable: true, get() { return s; },
    set(v) { if (v && v.put && !v.__gated) { ['put', 'get', 'has', 'del', 'delIf'].forEach((verb) => { const f = v[verb]; if (!f) return;
        v[verb] = function (key) { if (read().broken) return Promise.reject(dead()); if (no(verb, key)) return Promise.reject(full());
          return f.apply(this, arguments); }; });
        const keys = v.keys; v.keys = function () { return read().broken ? Promise.resolve([]) : keys.apply(this, arguments); };
        v.__gated = true; }
      s = v; } }); })()"""
# THE PICTURE CHECK CAN BE MADE TO FAIL OR TO TAKE ITS TIME (the editor asks the browser to open a picked file before
# it takes it): the next so many asks answered "could not be opened", or each one held so many milliseconds.
DECODES = """(() => { let f; Object.defineProperty(window, 'skriblDecodeCheckImage', { configurable: true, get() { return f; },
    set(v) { f = function (file) { const n = +(sessionStorage.getItem('__failDecode') || 0);
        if (n > 0) { sessionStorage.setItem('__failDecode', String(n - 1)); return Promise.resolve('That image could not be opened'); }
        const slow = +(sessionStorage.getItem('__slowDecode') || 0);
        return slow ? new Promise((r) => setTimeout(() => v(file).then(r), slow)) : v(file); }; } }); })()"""
# A PAGE OF THE CODE BEFORE THE KEYS, as the browser's storage sees one: a writer of the slot with an id of its own
# that moves another tab's copy aside as it writes (that code's own slot.write, kept here as it was), answers the
# roll call, and keeps its photo, its song and its paper under the old one keys. It names its files by name alone.
# The suite cannot load that code itself (CI's checkout has no history); the rehearsal runs the real one
# (harness/tools/rehearse.py).
OLD_PAGE = """(k) => { const me = 'old' + Math.random().toString(36).slice(2) + Date.now().toString(36); let adopted = null;
  const owner = () => { try { return JSON.parse(localStorage.getItem(k + ':owner') || 'null'); } catch (e) { return null; } };
  const mine = (o) => !o || !o.w || o.w === me || !!(adopted && o.w === adopted.w && o.at === adopted.at);
  const chan = new BroadcastChannel('skribl-tabs:' + k);
  chan.onmessage = (e) => { if ((e.data || {}).who) chan.postMessage({ here: me }); };
  window.O = { id: me,
    write(text) { const o = owner(), cur = localStorage.getItem(k);
      if (cur && !mine(o)) localStorage.setItem(k + ':waiting:' + o.w, JSON.stringify({ w: o.w, at: o.at, data: cur }));
      localStorage.setItem(k, text); localStorage.setItem(k + ':owner', JSON.stringify({ w: me, at: Date.now() })); adopted = null;
      localStorage.removeItem(k + ':waiting:' + me); } }; }"""
LAY_OLD = """async (o) => { const S = SkriblDraftStore, blob = (x) => new Blob([new Uint8Array(x.bytes)], { type: x.type });
  if (o.photo) await S.put('pad:photo', { blob: blob(o.photo), name: o.photo.name, type: o.photo.type, savedAt: o.at || Date.now() });
  if (o.music) await S.put('pad:music', { blob: blob(o.music), name: o.music.name, type: o.music.type, savedAt: o.at || Date.now() });
  if (o.wrap) await S.put('pad:wrap', { json: o.wrap });
  if (o.text && window.O) window.O.write(o.text); }"""
# A real drawing's copy and its bytes, as this code keeps them, with the keys taken off the copy: what the code
# before kept. `text2` is the same drawing drawn on (its name says so).
TAKE_OLD = """async (k) => { const d = JSON.parse(localStorage.getItem(k)), S = SkriblDraftStore;
  const arr = async (rec) => (rec && rec.blob) ? { bytes: Array.from(new Uint8Array(await rec.blob.arrayBuffer())), name: rec.name, type: rec.type } : null;
  const out = { photo: d.photoMeta && d.photoMeta.id ? await arr(await S.get('pad:photo:' + d.photoMeta.id)) : null,
                music: d.musicMeta && d.musicMeta.id ? await arr(await S.get('pad:music:' + d.musicMeta.id)) : null,
                wrap: d.wrap && d.wrap.id ? ((await S.get('pad:wrap:' + d.wrap.id)) || {}).json || null : null };
  if (d.photoMeta) delete d.photoMeta.id; if (d.musicMeta) delete d.musicMeta.id; if (d.wrap) delete d.wrap.id;
  out.text = JSON.stringify(d); d.title = 'Drawn on in the old page'; out.text2 = JSON.stringify(d); return out; }"""
LIBS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skribl", "static", "lib")


def old_page(ctx):
    pg = ctx.new_page()
    pg.goto(BASE + "/api/skribls", wait_until="load")
    with open(os.path.join(LIBS, "draftstore.js"), encoding="utf-8") as fh:
        pg.evaluate(fh.read())            # the store's own module, for its bytes
    pg.evaluate(OLD_PAGE, KEY)
    return pg


def unanswering(pg, ms=2500):
    """A tab that answers nothing for a while, as one asleep in the background does, or one that is busy: its page
    runs nothing (a tab cannot be put to sleep in this browser: asked, it stayed awake and answered). It begins a
    moment after this returns; `pg.evaluate("1")` waits for it to be back."""
    pg.evaluate("(ms) => { setTimeout(() => { const t = Date.now(); while (Date.now() - t < ms) {} }, 30); }", ms)
    pg.wait_for_timeout(1)


def quiet(pg, timeout=12000):
    """The page's saves are written and nothing more is on its way: the copy and the store's keys the same twice, 0.4 s apart."""
    was, waited = None, 0
    while waited < timeout:
        until(pg, "() => durableRev === draftRev", timeout=4000)
        now = pg.evaluate("(k) => window.SkriblDraftStore.keys().then(ks => [localStorage.getItem(k), ks.filter(x => String(x).indexOf('pad:') === 0).sort().join()])", KEY)
        if now == was:
            return True
        was = now
        pg.wait_for_timeout(400)
        waited += 400
    return False


def new_paper(pg, rgb):
    pg.evaluate(NEW_PAPER, list(rgb))
    until(pg, PAPER_IS, timeout=10000)


def shown(pg, title=False):
    """What the Pad shows of a drawing's files: each waited for, none raising."""
    until(pg, PHOTO_ON, timeout=8000)
    until(pg, SONG_ON, timeout=8000)
    until(pg, PAPER_IS, timeout=6000)
    out = {"photo": pg.evaluate(PHOTO_ON), "rgb": pg.evaluate(PHOTO_RGB),
           "song": pg.evaluate("() => (audioEl && audioEl._fileName && Number.isFinite(audioDuration)) ? Math.round(audioDuration * 10) / 10 : null"),
           "paper": pg.evaluate(PAPER_IS), "asked for again": pg.evaluate("() => [!!pendingPhotoMeta, !!pendingMusicMeta]")}
    if title:
        out["name"] = pg.evaluate("() => (document.getElementById('skriblName') || {}).value || ''")
    return out


def reopen(pg):
    pg.reload(wait_until="load")
    until(pg, "() => window.__skriblBoot && window.__skriblBoot.pad && !!window.SkriblDraftStore", timeout=20000)


with sync_playwright() as p:
    b = p.chromium.launch()

    # ---------------------------------------------------------------------------------------------------------
    if part(1):
        print("\nOWNBYTES 1 — two tabs, two photos: each drawing comes back over its own")
        for label, name_a, name_b in (("of one name", "image.png", "image.png"), ("of two names", "hill.png", "moon.png")):
            ctx, st, errs = two_tabs(b, lambda pg: add_photo(pg, name_a, RED), lambda pg: add_photo(pg, name_b, BLUE))
            slot, waiting = st["slot"] or {}, st["waiting"]
            w0 = waiting[0] if waiting and isinstance(waiting[0], dict) else {}
            ids = [(slot.get("photo") or [None, None])[1], (w0.get("photo") or [None, None])[1]]
            check(f"two photos {label}: each tab's copy names its photo's own key, two keys, both in the store, and nothing under the old one key",
                  len(waiting) == 1 and all(ids) and ids[0] != ids[1]
                  and sorted(st["keys"]) == sorted("pad:photo:" + i for i in ids),
                  json.dumps(st))
            t, terrs = visit(ctx)
            until(t, PHOTO_ON, timeout=10000)
            newest = t.evaluate(PHOTO_RGB)
            open_it(t)
            try:
                until(t, PHOTO_ON, timeout=10000)
            except Exception:  # noqa: BLE001 -- the row says what is there
                pass
            other = {"photo": t.evaluate(PHOTO_ON), "rgb": t.evaluate(PHOTO_RGB), "name": t.evaluate("() => photoBgImg && photoBgImg._fileName"),
                     "asked for again": t.evaluate("() => !!pendingPhotoMeta"), "points": t.evaluate("() => strokes.length")}
            check(f"two photos {label}: the newest drawing opens over its own photo (blue), and \"Open it\" brings the other back"
                  f" over ITS own (red), by its own name, nothing asked for again",
                  near(newest, BLUE) and other["photo"] is True and near(other["rgb"], RED) and other["name"] == name_a
                  and other["asked for again"] is False and other["points"] > 0,
                  json.dumps({"the newest": newest, "the other": other}))
            check(f"two photos {label}: no page errors", not errs and not terrs, "; ".join((errs + terrs)[:2]))
            ctx.close()

    # ---------------------------------------------------------------------------------------------------------
    if part(2):
        print("\nOWNBYTES 2 — a song each, of one name")
        ctx, st, errs = two_tabs(b, lambda pg: add_song(pg, "song.wav", 0.4), lambda pg: add_song(pg, "song.wav", 0.9))
        t, terrs = visit(ctx)
        until(t, "() => !!(audioEl && audioEl._fileName) && Number.isFinite(audioDuration) && audioDuration > 0", timeout=15000)
        newest = t.evaluate("() => Math.round(audioDuration * 10) / 10")
        open_it(t)
        try:
            until(t, "() => !!(audioEl && audioEl._fileName) && Number.isFinite(audioDuration) && audioDuration > 0", timeout=15000)
        except Exception:  # noqa: BLE001
            pass
        other = t.evaluate("() => ({ seconds: Number.isFinite(audioDuration) ? Math.round(audioDuration * 10) / 10 : null, name: audioEl && audioEl._fileName, 'asked for again': !!pendingMusicMeta })")
        check("two songs of one name: the newest drawing has its own (0.9 s), and \"Open it\" brings the other back with ITS own (0.4 s)",
              newest == 0.9 and other == {"seconds": 0.4, "name": "song.wav", "asked for again": False}
              and len([k for k in st["keys"] if k.startswith("pad:music:")]) == 2 and "pad:music" not in st["keys"],
              json.dumps({"the newest": newest, "the other": other, "kept": st}))
        check("two songs: no page errors", not errs and not terrs, "; ".join((errs + terrs)[:2]))
        ctx.close()

    # ---------------------------------------------------------------------------------------------------------
    if part(3):
        print("\nOWNBYTES 3 — a wrap's paper each")
        PAPER = """(rgb) => { const c = document.createElement('canvas'); c.width = 96; c.height = 72; const g = c.getContext('2d');
          g.fillStyle = 'rgb(' + rgb.join(',') + ')'; g.fillRect(0, 0, 96, 72); for (let i = 0; i < rgb[0] % 7 + 3; i++) g.clearRect(i * 9, i * 5, 4, 4);
          const pic = c.toDataURL('image/png');
          // The paper is made in its own time (its picture is laid in first): waited for, then the drawing is saved with it.
          return Promise.resolve(SkriblWrapPaper.fresh({ picture: pic, drawing: { version: 2, frames: [{ strokes: [] }] } }))
            .then(() => { scheduleAutosave(); return pic.length; }); }"""
        MINE = "() => { const k = SkriblWrapPaper.keep(); return k && k.fresh && k.fresh.picture ? k.fresh.picture.length : null; }"
        made = {}
        def paper(pg, who, rgb):
            pg.evaluate(PAPER, list(rgb))
            until(pg, MINE, timeout=10000)
            made[who] = pg.evaluate(MINE)       # the paper as the Pad keeps it: its picture's own length says which it is
            until(pg, "() => { const t = localStorage.getItem('skribl_autosave_v1'); try { const d = JSON.parse(t); return !!(d && d.wrap && d.wrap.id); } catch (e) { return false; } }",
                                 timeout=15000)
        ctx, st, errs = two_tabs(b, lambda pg: paper(pg, "a", RED), lambda pg: paper(pg, "b", BLUE))
        t, terrs = visit(ctx)
        try:
            until(t, MINE, timeout=10000)
        except Exception:  # noqa: BLE001
            pass
        newest = t.evaluate(MINE)
        open_it(t)
        try:
            until(t, MINE, timeout=10000)
        except Exception:  # noqa: BLE001
            pass
        other = t.evaluate(MINE)
        slot, w0 = st["slot"] or {}, (st["waiting"] or [{}])[0]
        wraps = [(slot.get("wrap") or [None, None])[1], ((w0 or {}).get("wrap") or [None, None])[1] if isinstance(w0, dict) else None]
        check("two wraps, a new paper each: each copy names its paper's own key, and each drawing comes back wrapped in its own"
              " (the picture's own length says which)",
              made.get("a") != made.get("b") and all(wraps) and wraps[0] != wraps[1] and "pad:wrap" not in st["keys"]
              and newest == made.get("b") and other == made.get("a"),
              json.dumps({"made": made, "the newest": newest, "the other": other, "keys": st["keys"], "named": wraps}))
        check("two wraps: no page errors", not errs and not terrs, "; ".join((errs + terrs)[:2]))
        ctx.close()

    # ---------------------------------------------------------------------------------------------------------
    if part(4):
        print("\nOWNBYTES 4 — Keep for later files a waiting drawing with its photo")
        ctx, st, errs = two_tabs(b, lambda pg: add_photo(pg, "image.png", RED), lambda pg: add_photo(pg, "image.png", BLUE))
        t, terrs = visit(ctx)
        said = []
        t.evaluate("""() => { window.__said = []; const el = document.getElementById('toast'); if (!el) return;
          new MutationObserver(() => { const w = el.textContent.trim(); if (w) window.__said.push(w); }).observe(el, { childList: true, characterData: true, subtree: true }); }""")
        t.click(".othertab-later")
        try:
            until(t, "() => !document.querySelector('.othertab:not([hidden])')", timeout=15000)
        except Exception:  # noqa: BLE001
            pass
        said = t.evaluate("() => window.__said")
        drafts = [d for d in (t.evaluate("() => window.SkriblSavedDrafts.list()") or []) if (d.get("title") or "").startswith("From another tab")]
        still = t.evaluate(STATE, KEY)["waiting"]
        # The draft is opened on a Pad with no drawing of its own, so nothing is asked first: the newest drawing (its
        # photo blue) is taken out of the slot from a page with no editor.
        t.goto(BASE + "/api/skribls")
        t.evaluate("(k) => { localStorage.removeItem(k); localStorage.removeItem(k + ':owner'); }", KEY)
        t.close()
        opened = None
        if drafts:
            d = open_pad(ctx, f"/skribl-pad?draft={drafts[0]['id']}")
            try:
                until(d, PHOTO_ON, timeout=10000)
            except Exception:  # noqa: BLE001
                pass
            opened = {"photo": d.evaluate(PHOTO_ON), "rgb": d.evaluate(PHOTO_RGB), "points": d.evaluate("() => strokes.length")}
            d.close()
        check("Keep for later on a waiting drawing that has a photo: it is filed in Drafts WITH its own photo (red), the waiting"
              " copy goes, the note says where it went; and the draft, opened, has the photo and its line",
              len(drafts) == 1 and not still and any("Drafts" in w or "drafts" in w for w in said)
              and bool(opened) and opened["photo"] is True and near(opened["rgb"], RED) and opened["points"] > 0,
              json.dumps({"kept": len(drafts), "still waiting": len(still), "said": said, "opened": opened}))
        check("Keep for later: no page errors", not errs and not terrs, "; ".join((errs + terrs)[:2]))
        ctx.close()

    # ---------------------------------------------------------------------------------------------------------
    if part(5):
        print("\nOWNBYTES 5 — a copy from before this, and a restore that writes nothing")
        ctx = b.new_context()
        ctx.add_init_script(SPY)
        pg = open_pad(ctx)
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:160]))
        ink(pg); add_photo(pg, "image.png", RED); kept(pg)
        before = pg.evaluate(STATE, KEY)
        # A reload of a copy that names its key: the photo is back, and the store was asked to write nothing.
        pg.reload(wait_until="load")
        until(pg, "() => window.__skriblBoot && window.__skriblBoot.pad", timeout=20000)
        until(pg, PHOTO_ON, timeout=10000)
        until(pg, "() => typeof _bytesAskedAt !== 'undefined' && draftIsDurable()", timeout=15000)
        pg.wait_for_timeout(4200)   # past where a copy from before this would be given its key (3 s): none is written
        quiet = {"puts": [k for k in pg.evaluate("() => window.__puts") if k.startswith("pad:")], "rgb": pg.evaluate(PHOTO_RGB)}
        check("a copy that names its photo's key: a reload brings the photo back and writes no bytes (the store asked for no put)",
              quiet["puts"] == [] and near(quiet["rgb"], RED), json.dumps(quiet))
        check("a copy that names its key: no page errors", not errs, "; ".join(errs[:2]))
        ctx.close()

        # A COPY FROM BEFORE THIS: a file named and no key, its bytes under the old one key. Made from a real drawing's
        # own copy (its key taken off) and laid in a clean browser as the old code left one, from a page with no editor.
        ctx = b.new_context()
        pg = open_pad(ctx)
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:160]))
        ink(pg); add_photo(pg, "image.png", RED); kept(pg)
        old = pg.evaluate("""async (k) => { const d = JSON.parse(localStorage.getItem(k)), id = d.photoMeta.id;
          const rec = await SkriblDraftStore.get('pad:photo:' + id);
          delete d.photoMeta.id;
          return { id, text: JSON.stringify(d), bytes: Array.from(new Uint8Array(await rec.blob.arrayBuffer())), name: rec.name, type: rec.type }; }""", KEY)
        pg.close()
        ctx.close()
        ctx = b.new_context()
        ctx.add_init_script(SPY)
        seed = open_pad(ctx)            # the store is the editors' own page's: its bytes are laid from there...
        seed.evaluate("""(o) => SkriblDraftStore.put('pad:photo', { blob: new Blob([new Uint8Array(o.bytes)], { type: o.type }), name: o.name, type: o.type, savedAt: Date.now() })""", old)
        seed.goto(BASE + "/api/skribls")   # ...and its copy from a page with no editor, so nothing writes the slot after it
        seed.evaluate("([k, t]) => { localStorage.setItem(k, t); localStorage.removeItem(k + ':owner'); }", [KEY, old["text"]])
        seed.close()
        pg = open_pad(ctx)
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:160]))
        until(pg, PHOTO_ON, timeout=10000)
        back = {"rgb": pg.evaluate(PHOTO_RGB), "asked for again": pg.evaluate("() => !!pendingPhotoMeta")}
        try:
            until(pg, "() => !!_mediaId.photo", timeout=15000)
        except Exception:  # noqa: BLE001
            pass
        own = pg.evaluate("() => _mediaId.photo")
        puts = [k for k in pg.evaluate("() => window.__puts") if k.startswith("pad:")]
        mid = pg.evaluate(STATE, KEY)       # the copy still names no key: the old one key is still this drawing's
        ink(pg, 60); kept(pg)
        after = pg.evaluate(STATE, KEY)
        named = ((after["slot"] or {}).get("photo") or [None, None])[1]
        check("a copy from before this (a file named, no key; its bytes under the old one key): the photo comes back (red), nothing"
              " asked for again; it is given a key of its own with ONE write, behind everything, the old one key kept beside it"
              " while the copy still names none; and the next save names the key of its own",
              near(back["rgb"], RED) and back["asked for again"] is False and bool(own) and puts == ["pad:photo:" + str(own)]
              and "pad:photo" in mid["keys"] and "pad:photo:" + str(own) in mid["keys"] and named == own,
              json.dumps({"back": back, "its own key": own, "puts": puts, "before the next save": mid, "the next save names": named}))
        pg.evaluate("() => padBytes.sweep(true)")   # (the page's own comes five seconds after it opened: asked for here, so the row waits for nothing)
        gone = pg.evaluate("() => SkriblDraftStore.keys().then(ks => ks.filter(k => String(k).indexOf('pad:') === 0).sort())")
        pg.reload(wait_until="load")
        until(pg, "() => window.__skriblBoot && window.__skriblBoot.pad", timeout=20000)
        try:
            until(pg, PHOTO_ON, timeout=10000)
        except Exception:  # noqa: BLE001
            pass
        check("...and once every copy names a key of its own, the sweep takes the old one key and nothing else; a reload still has"
              " the photo",
              gone == ["pad:photo:" + str(own)] and pg.evaluate(PHOTO_ON) is True and near(pg.evaluate(PHOTO_RGB), RED),
              json.dumps({"left in the store": gone}))
        check("a copy from before this: no page errors", not errs, "; ".join(errs[:2]))

        # ...AND ITS KEY OF ITS OWN IS HELD WHILE IT IS WRITTEN. The store's writes are done off the page, so a key can
        # be in the store before the page hears that it is: nothing names it yet, this page made it, and no copy was
        # ever written with it. A sweep in that moment must leave it. Made to happen: the write lands, its answer is
        # kept back, the sweep runs, the answer is let through.
        held = pg.evaluate("""async () => { const S = SkriblDraftStore, put = S.put; let release; const gate = new Promise((r) => { release = r; });
          S.put = (k, v) => String(k).indexOf('pad:photo:') === 0 ? put.call(S, k, v).then((r) => gate.then(() => r)) : put.call(S, k, v);
          const was = _mediaId.photo; _mediaId.photo = null;      // as a file back from the old one key stands, before its own key
          ownKeyFor('photo');
          let key = null;
          for (let i = 0; i < 80 && !key; i++) { key = (await S.keys()).find((k) => String(k).indexOf('pad:photo:') === 0 && k !== 'pad:photo:' + was) || null;
            if (!key) await new Promise((r) => setTimeout(r, 50)); }
          const taken = await padBytes.sweep(false);
          const stillThere = (await S.keys()).indexOf(key) >= 0;
          flushPadDraft();   // a copy written in this moment: the key is not this drawing's until its bytes are known to be there
          const namedEarly = (JSON.parse(localStorage.getItem('skribl_autosave_v1')).photoMeta || {}).id || null;
          release(); S.put = put;
          for (let i = 0; i < 80 && !_mediaId.photo; i++) await new Promise((r) => setTimeout(r, 50));
          return { key, taken, stillThere, namedEarly, named: _mediaId.photo ? 'pad:photo:' + _mediaId.photo : null }; }""")
        ink(pg, 90); kept(pg)
        pg.reload(wait_until="load")
        until(pg, "() => window.__skriblBoot && window.__skriblBoot.pad", timeout=20000)
        try:
            until(pg, PHOTO_ON, timeout=10000)
        except Exception:  # noqa: BLE001
            pass
        check("...a key of its own still being written (in the store, its answer not yet back) is this page's to keep: a sweep in"
              " that moment leaves it, and a copy written in that moment names no key yet (its bytes are not known to be there);"
              " the page then holds it by that key, and a reload has the photo",
              bool(held["key"]) and held["stillThere"] is True and held["key"] not in held["taken"] and held["namedEarly"] is None
              and held["named"] == held["key"]
              and pg.evaluate(PHOTO_ON) is True and near(pg.evaluate(PHOTO_RGB), RED),
              json.dumps(held))

        # A PHOTO ASKED FOR AGAIN, PICKED BY HAND. Its bytes went missing (deleted here); the Pad asks for it; the person
        # picks it again. A copy written WHILE the new file is still being read must already lead to the new bytes.
        pg.evaluate("() => SkriblDraftStore.del('pad:photo:' + _mediaId.photo)")
        pg.reload(wait_until="load")
        until(pg, "() => window.__skriblBoot && window.__skriblBoot.pad", timeout=20000)
        until(pg, "() => !!pendingPhotoMeta && !_restoring.photo", timeout=10000)
        asked = pg.evaluate("() => ({ asked: !!pendingPhotoMeta, id: pendingPhotoMeta && pendingPhotoMeta.id })")
        pg.evaluate("""() => { const real = skriblDecodeCheckImage; window.__slow = true;
          skriblDecodeCheckImage = (f) => new Promise((r) => setTimeout(() => real(f).then(r), 1500)); }""")
        pg.set_input_files("#photoInput", {"name": "image.png", "mimeType": "image/png", "buffer": png(RED)})
        until(pg, "(old) => !!_mediaId.photo && _mediaId.photo !== old", arg=asked["id"], timeout=8000)
        during = pg.evaluate("""(k) => { flushPadDraft(); const d = JSON.parse(localStorage.getItem(k));
          return { reading: !photoAttached(), names: d.photoMeta ? d.photoMeta.id : null, holds: _mediaId.photo }; }""", KEY)
        until(pg, PHOTO_ON, timeout=10000)
        kept(pg)
        pg.reload(wait_until="load")
        until(pg, "() => window.__skriblBoot && window.__skriblBoot.pad", timeout=20000)
        try:
            until(pg, PHOTO_ON, timeout=10000)
        except Exception:  # noqa: BLE001
            pass
        check("a photo asked for again and picked by hand: a copy written while the new file is still being read already names the"
              " new file's key, not the one whose bytes never came; and a reload has the photo, nothing asked for again",
              asked["asked"] is True and bool(asked["id"]) and during["reading"] is True and during["names"] == during["holds"] != asked["id"]
              and pg.evaluate(PHOTO_ON) is True and pg.evaluate("() => !!pendingPhotoMeta") is False,
              json.dumps({"asked for": asked, "written while it was read": during}))
        check("a copy from before this, and after: no page errors", not errs, "; ".join(errs[:2]))
        ctx.close()

    # ---------------------------------------------------------------------------------------------------------
    if part(6):
        print("\nOWNBYTES 6 — the sweep's rule")
        ctx = b.new_context()
        pg = open_pad(ctx)
        rule = pg.evaluate("""async () => {
          const now = Date.now(), DAY = 864e5, id = (t, r) => t.toString(36) + '.' + r;
          const old = id(now - 2 * DAY, 'aaaaaaaa'), oldNamed = id(now - 3 * DAY, 'bbbbbbbb'), young = id(now - 60000, 'cccccccc'),
                held = id(now - 5 * DAY, 'dddddddd'), oldSong = id(now - 9 * DAY, 'eeeeeeee');
          const run = async (o) => {
            const keys = new Set(['pad:photo:' + old, 'pad:photo:' + oldNamed, 'pad:photo:' + young, 'pad:photo:' + held, 'pad:music:' + oldSong,
                                  'pad:photo', 'pad:music', 'pad:wrap', 'saved:index', 'saved:abc', 'flip:draft', 'pad:photographs']);
            const recs = { 'pad:photo': { savedAt: now - 2 * DAY }, 'pad:music': { savedAt: now - 60000 }, 'pad:wrap': { json: '{}' } };
            const store = { keys: async () => [...keys], del: async (k) => { keys.delete(k); return true; }, get: async (k) => recs[k] };
            const B = SkriblOtherTab.bytes({ store, bases: ['pad:photo', 'pad:music', 'pad:wrap'], live: () => (o.live || [held]),
              texts: () => ('texts' in o ? o.texts : ['{"photoMeta":{"name":"x","id":"' + oldNamed + '"}}']),
              legacy: (base) => (o.legacy || []).indexOf(base) >= 0,
              alone: o.alone === 'throws' ? (() => { throw new Error('no roll call'); }) : (() => Promise.resolve(!!o.alone)) });
            const mine = B.mint(), mineWritten = B.mint();
            keys.add('pad:photo:' + mine); keys.add('pad:photo:' + mineWritten);
            B.wrote('{"photoMeta":{"name":"y","id":"' + mineWritten + '"}}');
            const taken = (await B.sweep(!!o.old)).map((k) => k.replace(mine, 'MINE').replace(mineWritten, 'MINE-WRITTEN')).sort();
            return { taken, left: [...keys].map((k) => k.replace(mine, 'MINE').replace(mineWritten, 'MINE-WRITTEN')).sort() };
          };
          const tag = (r) => JSON.parse(JSON.stringify(r).split(old).join('OLD').split(oldNamed).join('OLD-NAMED').split(young).join('YOUNG').split(held).join('HELD').split(oldSong).join('OLD-SONG'));
          const fake = () => SkriblOtherTab.bytes({ store: { keys: async () => ['pad:photo:x'] }, bases: [], texts: () => [] });
          return { withOthers: tag(await run({})), alone: tag(await run({ alone: true })), noAnswer: tag(await run({ alone: 'throws' })),
                   olds: tag(await run({ old: true })), oldsNamed: tag(await run({ old: true, legacy: ['pad:photo', 'pad:wrap'] })),
                   oldsAlone: tag(await run({ old: true, alone: true })), oldsAloneNamed: tag(await run({ old: true, alone: true, legacy: ['pad:music'] })),
                   unread: tag(await run({ old: true, alone: true, texts: null })), none: tag(await run({ texts: [], live: [] })),
                   has: [await fake().has('pad:photo', 'x'), await fake().has('pad:photo', 'y')],
                   key: [fake().key('pad:photo', 'q'), fake().key('pad:photo', null)] }; }""")
        OTHERS = {"pad:photo:OLD-NAMED", "pad:photo:HELD", "pad:photo", "pad:music", "pad:wrap", "saved:index", "saved:abc", "flip:draft", "pad:photographs"}
        check("the sweep, with another tab open: what no copy names and nothing holds goes once it is a day old (a photo's, a"
              " song's), and at once if this page made it and never wrote a copy naming it; what a copy names, what the page"
              " holds, what is young, and what this page made and wrote, stay; so does every key that is not one of these kinds;"
              " and a roll call that cannot be made counts as somebody there",
              rule["withOthers"]["taken"] == ["pad:music:OLD-SONG", "pad:photo:MINE", "pad:photo:OLD"]
              and set(rule["withOthers"]["left"]) >= OTHERS | {"pad:photo:YOUNG", "pad:photo:MINE-WRITTEN"}
              and rule["noAnswer"]["taken"] == rule["withOthers"]["taken"],
              json.dumps({"taken": rule["withOthers"]["taken"], "left": rule["withOthers"]["left"], "no roll call": rule["noAnswer"]["taken"]}))
        check("...with NO other tab open, everything no copy names and nothing holds goes at once, young or old, this page's or"
              " not, as bytes always went when a drawing let them go; what a copy names and what the page holds stay",
              rule["alone"]["taken"] == ["pad:music:OLD-SONG", "pad:photo:MINE", "pad:photo:MINE-WRITTEN", "pad:photo:OLD", "pad:photo:YOUNG"]
              and set(rule["alone"]["left"]) == OTHERS,
              json.dumps(rule["alone"]))
        check("...the old one keys go only when asked for and when no copy names a file without a key: with another tab open, the"
              " photo's two days old and the paper's (it has no date: the old code named it before writing it) go and the song's a"
              " minute old stays; with none open, all three go at once; and one a copy still names stays either way",
              "pad:photo" in rule["olds"]["taken"] and "pad:wrap" in rule["olds"]["taken"] and "pad:music" in rule["olds"]["left"]
              and "pad:photo" in rule["oldsNamed"]["left"] and "pad:wrap" in rule["oldsNamed"]["left"]
              and {"pad:photo", "pad:music", "pad:wrap"} <= set(rule["oldsAlone"]["taken"])
              and "pad:music" in rule["oldsAloneNamed"]["left"] and "pad:photo" in rule["oldsAloneNamed"]["taken"],
              json.dumps({"asked": rule["olds"]["taken"], "named still": rule["oldsNamed"]["taken"], "alone": rule["oldsAlone"]["taken"],
                          "alone, the song's named still": rule["oldsAloneNamed"]["taken"]}))
        check("...and if the copies cannot all be read, NOTHING goes, alone or not; with no copy at all and nothing held, everything"
              " old does",
              rule["unread"]["taken"] == [] and "pad:photo:HELD" in rule["none"]["taken"] and "pad:photo:OLD-NAMED" in rule["none"]["taken"]
              and "pad:photo:YOUNG" in rule["none"]["left"],
              json.dumps({"unreadable": rule["unread"]["taken"], "no copies": rule["none"]["taken"]}))
        lists = pg.evaluate("""() => { const k = 'ownbytes_test_slot', s = SkriblOtherTab.slot(k), out = {};
          const clear = () => Object.keys(localStorage).filter((x) => x.indexOf(k) === 0).forEach((x) => localStorage.removeItem(x));
          clear(); out.empty = s.texts();
          localStorage.setItem(k, 'NEWEST'); localStorage.setItem(k + ':owner', JSON.stringify({ w: 'x', at: 1 }));
          localStorage.setItem(k + ':waiting:one', JSON.stringify({ w: 'one', at: 2, data: 'ONE' }));
          localStorage.setItem(k + ':waiting:' + s.id, JSON.stringify({ w: s.id, at: 3, data: 'MINE' }));
          out.all = s.texts().slice().sort();
          localStorage.setItem(k + ':waiting:two', '{"w":"two","at":4,"da');           // a copy that will not read
          out.unreadable = s.texts();
          localStorage.setItem(k + ':waiting:two', JSON.stringify({ w: 'two', at: 4 }));   // a copy with no drawing in it
          out.hollow = s.texts();
          clear(); return out; }""")
        check("...the slot's own list is every copy it keeps (the newest, each waiting one, this tab's own too), or NOTHING: one"
              " copy that will not read, or has no drawing in it, and the list is not given at all",
              lists == {"empty": [], "all": ["MINE", "NEWEST", "ONE"], "unreadable": None, "hollow": None}, json.dumps(lists))
        check("...a key is the kind and the id ('pad:photo:q'), the old one key with none; and the store is asked whether one is there",
              rule["key"] == ["pad:photo:q", "pad:photo"] and rule["has"] == [True, False], json.dumps({"key": rule["key"], "has": rule["has"]}))
        ctx.close()

    # ---------------------------------------------------------------------------------------------------------
    if part(7):
        print("\nOWNBYTES 7 — a file let go")
        ctx = b.new_context()
        pg = open_pad(ctx)
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:160]))
        ink(pg); add_photo(pg, "image.png", RED); kept(pg)
        had = pg.evaluate(STATE, KEY)
        pg.evaluate(BIN)
        until(pg, "() => !photoAttached()", timeout=8000)
        now = pg.evaluate(STATE, KEY)
        taken = pg.evaluate("() => padBytes.sweep(false)")
        check("a photo removed: the copy written as it goes names no photo; and, with no other tab open, the sweep takes its bytes",
              bool((had["slot"] or {}).get("photo")) and len(had["keys"]) == 1 and (now["slot"] or {}).get("photo") is None
              and taken == had["keys"] and pg.evaluate(STATE, KEY)["keys"] == [],
              json.dumps({"before": had, "after": now, "the sweep took": taken}))
        # A PHOTO CHANGED FOR ANOTHER, once the first is kept and named: the first one's bytes are nobody's after the
        # next save, and the pick itself asks for the sweep that takes them (five seconds on). Nothing else is waiting
        # to sweep: the one the page asked for as it opened, and the removal's, are called off first.
        pg.evaluate("() => { clearTimeout(_sweepTimer); _sweepOld = false; }")
        pg.set_input_files("#photoInput", {"name": "first.png", "mimeType": "image/png", "buffer": png(RED)})
        until(pg, PHOTO_ON, timeout=8000)
        kept(pg)
        first = pg.evaluate("() => _mediaId.photo")
        pg.evaluate("() => { clearTimeout(_sweepTimer); _sweepOld = false; }")
        pg.set_input_files("#photoInput", {"name": "second.png", "mimeType": "image/png", "buffer": png(BLUE)})
        until(pg, "(f) => !!_mediaId.photo && _mediaId.photo !== f", arg=first, timeout=8000)
        kept(pg)
        second = pg.evaluate("() => _mediaId.photo")
        both = pg.evaluate("() => window.SkriblDraftStore.keys().then(ks => ks.filter(k => String(k).indexOf('pad:photo:') === 0).sort())")
        # (Asked in a loop, each answer awaited: a wait_for_function whose question answers with a promise takes the
        # promise for its yes.)
        left = None
        for _ in range(60):
            left = pg.evaluate("() => window.SkriblDraftStore.keys().then(ks => ks.filter(k => String(k).indexOf('pad:photo:') === 0).sort())")
            if left == ["pad:photo:" + str(second)]:
                break
            pg.wait_for_timeout(250)
        check("a photo changed for another: both are in the store as the second is kept; then the first one's bytes, which no copy"
              " names any more, are taken by the sweep the pick itself asked for, and the second's are kept",
              bool(first) and bool(second) and first != second and "pad:photo:" + str(second) in both and "pad:photo:" + str(first) in both
              and left == ["pad:photo:" + str(second)]
              and ((pg.evaluate(STATE, KEY)["slot"] or {}).get("photo") or [None, None])[1] == second,
              json.dumps({"first": first, "second": second, "in the store as the second was kept": both, "left": left}))
        check("letting go: no page errors", not errs, "; ".join(errs[:2]))
        ctx.close()

        # WHAT NO DRAWING NAMES IS TAKEN AWAY BY THE PAGE ITSELF, a little after it opens: bytes left by a tab that was
        # closed before it wrote (a key of its own nobody names), and an old one key no copy needs. Laid in the store
        # from the Pad's own page, which is left before its own sweep; then the Pad is opened, alone, and waited on.
        ctx = b.new_context()
        seed = open_pad(ctx)
        left0 = seed.evaluate("""async () => { const bytes = new Blob(['left behind'], { type: 'image/png' });
          await SkriblDraftStore.put('pad:photo:' + (Date.now() - 5000).toString(36) + '.leftover', { blob: bytes, name: 'x.png', type: 'image/png', savedAt: Date.now() });
          await SkriblDraftStore.put('pad:music', { blob: bytes, name: 'old.wav', type: 'audio/wav', savedAt: Date.now() });
          return (await SkriblDraftStore.keys()).filter(k => String(k).indexOf('pad:') === 0).sort(); }""")
        seed.goto(BASE + "/api/skribls")
        seed.close()
        pg = open_pad(ctx)
        gone0 = None
        for _ in range(60):
            gone0 = pg.evaluate("() => window.SkriblDraftStore.keys().then(ks => ks.filter(k => String(k).indexOf('pad:') === 0).sort())")
            if gone0 == []:
                break
            pg.wait_for_timeout(250)
        check("what no drawing names is taken away by the page itself, a little after it opens, with no other tab open: bytes a"
              " closed tab left under a key nobody names, and an old one key no copy needs",
              len(left0) == 2 and "pad:music" in left0 and gone0 == [], json.dumps({"laid": left0, "left": gone0}))
        ctx.close()

        # ONE DRAWING OPEN IN TWO TABS. A draws it on a photo; B opens the Pad and has the same drawing, the same photo.
        # A removes the photo. B still shows it: its bytes are B's to keep, and B's reload has them.
        ctx = b.new_context()
        a = open_pad(ctx)
        errs = []
        a.on("pageerror", lambda e: errs.append(str(e)[:160]))
        ink(a, -160); add_photo(a, "image.png", RED); kept(a)
        bb = open_pad(ctx)
        bb.on("pageerror", lambda e: errs.append(str(e)[:160]))
        until(bb, PHOTO_ON, timeout=10000)
        kept(bb)
        key = bb.evaluate("() => 'pad:photo:' + _mediaId.photo")
        a.evaluate(BIN)
        until(a, "() => !photoAttached()", timeout=8000)
        swept = a.evaluate("() => padSlot.alone().then((alone) => padBytes.sweep(false).then((taken) => ({ alone, taken })))")
        there = bb.evaluate("(k) => SkriblDraftStore.get(k).then(r => !!(r && r.blob), () => false)", key)
        ink(bb, 60); kept(bb)
        bb.reload(wait_until="load")
        until(bb, "() => window.__skriblBoot && window.__skriblBoot.pad", timeout=20000)
        try:
            until(bb, PHOTO_ON, timeout=10000)
        except Exception:  # noqa: BLE001
            pass
        after = {"photo": bb.evaluate(PHOTO_ON), "rgb": bb.evaluate(PHOTO_RGB), "asked for again": bb.evaluate("() => !!pendingPhotoMeta")}
        check("one drawing open in two tabs, and one removes the photo: the other answers the roll call, so the sweep takes nothing;"
              " the photo it still shows is still in the store, and after it draws on and loads again it has the photo (red),"
              " nothing asked for again",
              swept == {"alone": False, "taken": []} and there is True and after["photo"] is True and near(after["rgb"], RED)
              and after["asked for again"] is False,
              json.dumps({"the sweep in the tab that removed it": swept, "still in the store": there, "the other tab after a reload": after}))
        check("two tabs, one drawing: no page errors", not errs, "; ".join(errs[:2]))
        ctx.close()

    # ---------------------------------------------------------------------------------------------------------
    if part(8):
        print("\nOWNBYTES 8 — a holder puts back what is missing")
        ctx = b.new_context()
        pg = open_pad(ctx)
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:160]))
        ink(pg); add_photo(pg, "image.png", RED); kept(pg)
        key = pg.evaluate("() => 'pad:photo:' + _mediaId.photo")
        gone = pg.evaluate("(k) => SkriblDraftStore.del(k).then(() => SkriblDraftStore.keys()).then(ks => ks.indexOf(k) < 0)", key)
        pg.evaluate("() => { _bytesAskedAt = 0; }")   # the asking is spaced half a minute apart; this is the next one
        ink(pg, 80)
        back = False
        for _ in range(80):
            if pg.evaluate("(k) => SkriblDraftStore.get(k).then(r => !!(r && r.blob && r.blob.size > 0), () => false)", key):
                back = True
                break
            pg.wait_for_timeout(250)
        kept(pg)
        pg.reload(wait_until="load")
        until(pg, "() => window.__skriblBoot && window.__skriblBoot.pad", timeout=20000)
        try:
            until(pg, PHOTO_ON, timeout=10000)
        except Exception:  # noqa: BLE001
            pass
        after = {"photo": pg.evaluate(PHOTO_ON), "rgb": pg.evaluate(PHOTO_RGB), "asked for again": pg.evaluate("() => !!pendingPhotoMeta")}
        check("the bytes deleted under an open tab: after its next save they are written again from the file in hand, under the same"
              " key, and a reload has the photo, nothing asked for again",
              gone is True and back and after == {"photo": True, "rgb": after["rgb"], "asked for again": False} and near(after["rgb"], RED),
              json.dumps({"deleted": gone, "written again": back, "after a reload": after}))
        check("a holder: no page errors", not errs, "; ".join(errs[:2]))
        ctx.close()

    # ---------------------------------------------------------------------------------------------------------
    if part(9):
        print("\nOWNBYTES 9 — a pick the editor refuses changes nothing")
        ctx = b.new_context()
        pg = open_pad(ctx)
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:160]))
        ink(pg); add_photo(pg, "image.png", RED); add_song(pg, "song.wav", 0.4); kept(pg)
        HELD = """() => ({ photo: [_mediaId.photo, _mediaFile.photo && _mediaFile.photo.name, mediaDraft.photo],
                          music: [_mediaId.music, _mediaFile.music && _mediaFile.music.name, mediaDraft.music], on: photoAttached() })"""
        held = pg.evaluate(HELD)
        SAME = "(h) => _mediaId.photo === h.photo[0] && !!_mediaFile.photo && _mediaFile.photo.name === h.photo[1] && _mediaId.music === h.music[0] && !!_mediaFile.music && _mediaFile.music.name === h.music[1]"
        seen = {}
        for what, sel, f in (("a text file as a photo", "#photoInput", {"name": "notes.txt", "mimeType": "text/plain", "buffer": b"not a picture"}),
                             ("a picture that will not open", "#photoInput", {"name": "broken.png", "mimeType": "image/png", "buffer": b"\x89PNG\r\n\x1a\n" + b"no picture here" * 8}),
                             ("a text file as a song", "#musicInput", {"name": "notes.txt", "mimeType": "text/plain", "buffer": b"not a song"})):
            pg.set_input_files(sel, f)
            try:
                # Taken for the drawing's as it is picked, and handed back as the editor refuses it: waited for by name.
                until(pg, SAME, arg=held, timeout=10000)
            except Exception:  # noqa: BLE001 -- the row says what is held
                pass
            pg.wait_for_timeout(300)   # (a refusal already said: nothing more is on its way)
            seen[what] = pg.evaluate(HELD)
        ink(pg, 70); kept(pg)
        st = pg.evaluate(STATE, KEY)
        pg.reload(wait_until="load")
        until(pg, "() => window.__skriblBoot && window.__skriblBoot.pad", timeout=20000)
        try:
            until(pg, PHOTO_ON, timeout=10000)
            until(pg, "() => !!(audioEl && audioEl._fileName) && Number.isFinite(audioDuration) && audioDuration > 0", timeout=15000)
        except Exception:  # noqa: BLE001
            pass
        after = {"photo": pg.evaluate(PHOTO_ON), "rgb": pg.evaluate(PHOTO_RGB),
                 "song": pg.evaluate("() => (audioEl && audioEl._fileName && Number.isFinite(audioDuration)) ? Math.round(audioDuration * 10) / 10 : null"),
                 "asked for again": pg.evaluate("() => [!!pendingPhotoMeta, !!pendingMusicMeta]")}
        slot = st["slot"] or {}
        check("a file the editor refuses, picked over a photo and over a song (a text file, a picture that will not open): the page"
              " holds the file, the key and the state it held, the photo still on the page; the copy written after names the same"
              " keys; and a reload has the photo (red) and the song (0.4 s), nothing asked for again",
              all(v == held for v in seen.values()) and len(seen) == 3 and held["photo"][2] == "durable" and held["music"][2] == "durable"
              and (slot.get("photo") or [None, None])[1] == held["photo"][0] and (slot.get("music") or [None, None])[1] == held["music"][0]
              and after["photo"] is True and near(after["rgb"], RED) and after["song"] == 0.4 and after["asked for again"] == [False, False],
              json.dumps({"held": held, "after each refusal": seen, "the copy names": [slot.get("photo"), slot.get("music")], "after a reload": after}))
        check("a refused pick: no page errors", not errs, "; ".join(errs[:2]))
        ctx.close()

    # =========================================================================================================
    # THE EDGES: what the fix's own cold read found (Dec 25), each made to happen here before it was mended.
    # ---------------------------------------------------------------------------------------------------------
    if part(10):
        print("\nOWNBYTES 10 — a page of the code before, still open beside a page of this")
        ctx = b.new_context()
        pg = open_pad(ctx)
        ink(pg); add_photo(pg, "a.png", RED); add_song(pg, "song.wav", 0.4); new_paper(pg, RED)
        until(pg, WRAP_NAMED, arg=KEY, timeout=15000)
        kept(pg); quiet(pg)
        made = pg.evaluate(PAPER_IS)
        old = pg.evaluate(TAKE_OLD, KEY)
        ctx.close()
        have = bool(old.get("photo")) and bool(old.get("music")) and bool(old.get("wrap")) and bool(made)

        def beside(sleeps):
            """The old page has a drawing on a photo, with a song, wrapped in a new paper, and stays open. A page of this
            code opens the Pad (the same drawing: it is the newest), draws on, and takes away what no drawing names.
            Then the old page draws on. Both close. The next visit opens the old page's drawing: with what?"""
            ctx = b.new_context()
            o = old_page(ctx)
            o.evaluate(LAY_OLD, old)
            n = open_pad(ctx)
            errs = []
            n.on("pageerror", lambda e: errs.append(str(e)[:160]))
            first = shown(n)
            # Each file is given a key of its own a little after it is back (three seconds, behind everything), and the
            # copy names it from the save after that.
            until(n, "() => !!_mediaId.photo && !!_mediaId.music", timeout=15000)
            ink(n, 60); kept(n); quiet(n)
            named = n.evaluate(STATE, KEY)["slot"]
            if sleeps:
                unanswering(o)
                n.wait_for_timeout(150)
            taken = n.evaluate("() => padBytes.sweep(true)")
            n.wait_for_timeout(500)
            o.evaluate("(t) => window.O.write(t)", old["text2"])   # (waits for the old page to be back)
            n.close(); o.close()
            t = open_pad(ctx)
            t.on("pageerror", lambda e: errs.append(str(e)[:160]))
            got = shown(t, title=True)
            ctx.close()
            return first, named, taken, got, errs

        for sleeps, label in ((False, "awake"), (True, "answering nothing while this page takes away what nobody names")):
            first, named, taken, got, errs = beside(sleeps)
            check(f"an old page ({label}): the page of this code opens its drawing whole (the photo, the song, the paper) and names"
                  f" keys of its own for them",
                  have and first["photo"] is True and near(first["rgb"], RED) and first["song"] == 0.4 and first["paper"] == made
                  and bool(named) and all((named.get(x) or [None, None])[1] for x in ("photo", "music", "wrap")),
                  json.dumps({"opened": first, "its copy names": named}))
            check(f"an old page ({label}): it draws on after that, and its drawing, the newest, comes back over ITS PHOTO (red), nothing"
                  f" asked for again",
                  got.get("name") == "Drawn on in the old page" and got["photo"] is True and near(got["rgb"], RED) and got["asked for again"][0] is False,
                  json.dumps({"the sweep took": taken, "the next visit": got}))
            check(f"an old page ({label}): ...and with ITS SONG (0.4 s), nothing asked for again",
                  got["song"] == 0.4 and got["asked for again"][1] is False, json.dumps(got))
            check(f"an old page ({label}): ...and wrapped in ITS PAPER (the picture's own length says which)",
                  bool(made) and got["paper"] == made, json.dumps({"made": made, "the next visit": got["paper"]}))
            check(f"an old page ({label}): no page errors", not errs, "; ".join(errs[:2]))

        # THE OLD PAGE HAS POSTED: its code takes the copy away and keeps the photo on the page, for the next drawing
        # to name. So there is a photo under the old one key that no copy names, put there the day before yesterday,
        # while a page of this code opens and tidies. Then the old page draws its next drawing on that photo.
        ctx = b.new_context()
        o = old_page(ctx)
        o.evaluate(LAY_OLD, {"photo": old.get("photo"), "at": 0})
        o.evaluate("""async () => { const r = await SkriblDraftStore.get('pad:photo'); r.savedAt = Date.now() - 2 * 864e5; await SkriblDraftStore.put('pad:photo', r); }""")
        n = open_pad(ctx)
        taken = n.evaluate("() => padBytes.sweep(true)")
        n.wait_for_timeout(500)
        d = json.loads(old["text2"]); d.pop("musicMeta", None); d.pop("wrap", None)
        o.evaluate("(t) => window.O.write(t)", json.dumps(d))
        n.close(); o.close()
        t = open_pad(ctx)
        until(t, PHOTO_ON, timeout=8000)
        got = {"photo": t.evaluate(PHOTO_ON), "rgb": t.evaluate(PHOTO_RGB), "asked for again": t.evaluate("() => !!pendingPhotoMeta")}
        check("an old page that has posted keeps its photo on the page with no copy naming it (its code's way): a page of this code"
              " opening meanwhile does not take it from under it, and the old page's next drawing comes back over it (red)",
              have and got["photo"] is True and near(got["rgb"], RED) and got["asked for again"] is False,
              json.dumps({"the sweep took": taken, "the next visit": got}))
        ctx.close()

    # ---------------------------------------------------------------------------------------------------------
    if part(11):
        print("\nOWNBYTES 11 — a paper's bytes: written once, and named once they have landed")
        ctx = b.new_context()
        ctx.add_init_script(GATES)
        pg = open_pad(ctx)
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:160]))
        ink(pg); new_paper(pg, RED)
        until(pg, WRAP_NAMED, arg=KEY, timeout=15000)
        kept(pg); quiet(pg)
        made = pg.evaluate(PAPER_IS)
        k1 = pg.evaluate(WRAP_NAMED, KEY)
        # TEN SMALL CHANGES (See-through, as the Post sheet's slider makes them), a save after each.
        for i in range(1, 11):
            pg.evaluate("(n) => { SkriblWrapPaper.see(n); scheduleAutosave(); }", i * 5)
            until(pg, "() => durableRev === draftRev", timeout=8000)
            pg.wait_for_timeout(120)
        quiet(pg)
        wraps = [k for k in pg.evaluate(PAD_KEYS) if k.startswith("pad:wrap")]
        named = pg.evaluate(WRAP_NAMED, KEY)
        reopen(pg); until(pg, PAPER_IS, timeout=8000)
        back = {"paper": pg.evaluate(PAPER_IS), "see": pg.evaluate("() => SkriblWrapPaper.state().see")}
        check("a paper's see-through changed ten times, saved each time: the store holds ONE copy of the paper, under the key the"
              " drawing's copy names (it held eleven, each the whole paper); and a reload has the paper, as see-through as it was left",
              bool(made) and wraps == ["pad:wrap:" + str(named)] and back == {"paper": made, "see": 50},
              json.dumps({"in the store": wraps, "the copy names": named, "after a reload": back}))
        # A SMALL CHANGE, AND THE STORE REFUSES THE NEXT WRITE (a full disk): the paper that was kept is still the drawing's.
        pg.evaluate("() => window.__refuse({ put: ['pad:wrap'] })")
        pg.evaluate("() => { SkriblWrapPaper.see(77); scheduleAutosave(); }")
        until(pg, "() => durableRev === draftRev", timeout=8000)
        pg.wait_for_timeout(600)
        pg.evaluate("() => window.__refuse({})")
        reopen(pg); until(pg, PAPER_IS, timeout=8000)
        back = {"paper": pg.evaluate(PAPER_IS), "see": pg.evaluate("() => SkriblWrapPaper.state().see")}
        check("...a small change made while the store refuses every write of a paper: a reload still has the paper (it had none: the"
              " copy named a key nothing was ever written under), with the change",
              back == {"paper": made, "see": 77}, json.dumps({"made": made, "after a reload": back}))
        # ANOTHER PAPER, AND ITS WRITE DOES NOT LAND: the copy goes on naming the one that is kept, the pill does not
        # say Saved, and a page that goes then comes back in the paper that was kept. Then the store takes writes
        # again: the new one lands, is named, and the old one's bytes go.
        quiet(pg)
        kept_key = pg.evaluate(WRAP_NAMED, KEY)
        pg.evaluate("() => window.__refuse({ put: ['pad:wrap'] })")
        new_paper(pg, BLUE)
        until(pg, "(m) => { const k = SkriblWrapPaper.keep(); return !!(k && k.fresh && k.fresh.picture && k.fresh.picture.length !== m); }", arg=made, timeout=8000)
        made2 = pg.evaluate(PAPER_IS)
        # A copy made at any moment (Open it makes one, a page going makes one) names only a paper whose bytes are there.
        early = pg.evaluate("""() => { const w = serializeAutosave().wrap || {}; return SkriblDraftStore.keys().then((ks) => ({ id: w.id || null, there: !w.id || ks.indexOf('pad:wrap:' + w.id) >= 0 })); }""")
        until(pg, "() => durableRev === draftRev", timeout=8000)
        pg.wait_for_timeout(900)
        during = {"the copy names": pg.evaluate(WRAP_NAMED, KEY), "pill": pg.evaluate(PILL), "safe to leave": pg.evaluate("() => draftIsDurable()")}
        reopen(pg); until(pg, PAPER_IS, timeout=8000)
        after = pg.evaluate(PAPER_IS)
        check("...another paper chosen while the store refuses its write: a copy made at any moment names only a paper whose bytes"
              " are in the store; the drawing's copy goes on naming the paper that is kept; the pill says so (amber, not Saved) and"
              " the drawing is not called safe to leave; and a reload comes back in the paper that was kept (it came back in none)",
              bool(made2) and made2 != made and early["there"] is True and during["the copy names"] == kept_key
              and bool(during["pill"]) and during["pill"]["amber"] is True and during["safe to leave"] is False and after == made,
              json.dumps({"made": [made, made2], "a copy made at once": early, "while it would not land": during, "after a reload": after}))
        pg.evaluate("() => window.__refuse({})")
        new_paper(pg, BLUE)
        until(pg, "(old) => { try { const d = JSON.parse(localStorage.getItem('skribl_autosave_v1')); return !!(d.wrap && d.wrap.id && d.wrap.id !== old); } catch (e) { return false; } }",
              arg=kept_key, timeout=15000)
        quiet(pg)
        k2 = pg.evaluate(WRAP_NAMED, KEY)
        pg.evaluate("() => padBytes.sweep(false)")
        wraps = [k for k in pg.evaluate(PAD_KEYS) if k.startswith("pad:wrap")]
        pill = pg.evaluate(PILL)
        reopen(pg); until(pg, PAPER_IS, timeout=8000)
        check("...and once the store takes writes again: the new paper lands under a key of its own, the copy names it, the pill is"
              " no longer amber, the paper before it is taken by the sweep, and a reload comes back in the new one",
              bool(k2) and k2 != kept_key and wraps == ["pad:wrap:" + str(k2)] and not (pill or {}).get("amber") and pg.evaluate(PAPER_IS) == made2,
              json.dumps({"named": k2, "in the store": wraps, "pill": pill, "after a reload": pg.evaluate(PAPER_IS)}))
        # A HOLDER PUTS THE PAPER BACK AT ONCE: its bytes deleted under an open tab are written again after the next
        # save that finds them gone, without waiting for another.
        quiet(pg)
        key = "pad:wrap:" + str(pg.evaluate(WRAP_NAMED, KEY))
        pg.evaluate("(k) => SkriblDraftStore.del(k)", key)
        pg.evaluate(ASK_NEXT)
        ink(pg, 90); kept(pg)
        back = False
        for _ in range(24):
            if key in pg.evaluate(PAD_KEYS):
                back = True
                break
            pg.wait_for_timeout(250)
        check("a paper's bytes deleted under an open tab: after ONE save they are written again, under the same key (it waited for a"
              " second save, which a page that goes never makes)", back, json.dumps({"key": key, "in the store": pg.evaluate(PAD_KEYS)}))
        # A PAPER STILL OWED WHEN THE DRAWING IS POSTED. The page opened while the store would not give the paper (its
        # bytes are there; the read failed). A post takes the drawing's copy away and leaves the wrap on the sheet for
        # the next drawing. The paper's bytes are still this page's to keep: the next drawing's copy names them.
        ink(pg, 20); kept(pg); quiet(pg)   # (a second save, so the paper's bytes are there whichever way the row above went)
        had = "pad:wrap:" + str(pg.evaluate(WRAP_NAMED, KEY)) in pg.evaluate(PAD_KEYS)
        pg.evaluate("() => window.__refuse({ get: ['pad:wrap'] })")
        reopen(pg)
        pg.wait_for_timeout(700)
        owed = pg.evaluate(PAPER_IS)
        pg.evaluate("() => { clearAutosave(); }")          # what a post does to the kept copy
        pg.evaluate("() => padBytes.sweep(true)")
        pg.evaluate("() => window.__refuse({})")
        ink(pg, 40); kept(pg); quiet(pg)
        reopen(pg); until(pg, PAPER_IS, timeout=8000)
        check("a paper the store would not give as the page opened (still owed), and then a post: its bytes are not taken away, the"
              " next drawing's copy names them, and a reload comes back in the paper",
              had and owed is None and pg.evaluate(PAPER_IS) == made2,
              json.dumps({"its bytes were in the store": had, "owed as it opened": owed, "after the next drawing and a reload": pg.evaluate(PAPER_IS)}))
        check("a paper's bytes: no page errors", not errs, "; ".join(errs[:2]))
        ctx.close()

    # ---------------------------------------------------------------------------------------------------------
    if part(12):
        print("\nOWNBYTES 12 — what another tab still holds is not taken from under it")
        # A PHOTO ATTACHED YESTERDAY (its key made 25 hours ago), the drawing open in two tabs. One removes the photo.
        ctx = b.new_context()
        pg = open_pad(ctx)
        ink(pg); add_photo(pg, "a.png", RED); kept(pg); quiet(pg)
        mat = pg.evaluate("""async ([k, ago]) => { const d = JSON.parse(localStorage.getItem(k)), rec = await SkriblDraftStore.get('pad:photo:' + d.photoMeta.id);
          const id = (Date.now() - ago).toString(36) + '.aaaaaaaa'; d.photoMeta.id = id;
          return { id, text: JSON.stringify(d), bytes: Array.from(new Uint8Array(await rec.blob.arrayBuffer())), name: rec.name, type: rec.type }; }""",
                          [KEY, 25 * 3600 * 1000])
        ctx.close()
        ctx = b.new_context()
        seed = old_page(ctx)            # (only for its store: the bytes are laid from a page with no editor)
        seed.evaluate("""([k, m]) => SkriblDraftStore.put('pad:photo:' + m.id, { blob: new Blob([new Uint8Array(m.bytes)], { type: m.type }), name: m.name, type: m.type,
            savedAt: Date.now() - 25 * 3600 * 1000 }).then(() => { localStorage.setItem(k, m.text); localStorage.removeItem(k + ':owner'); })""", [KEY, mat])
        seed.close()
        a = open_pad(ctx)
        errs = []
        a.on("pageerror", lambda e: errs.append(str(e)[:160]))
        until(a, PHOTO_ON, timeout=10000)
        ink(a, -120); kept(a); quiet(a)
        bb = open_pad(ctx)
        bb.on("pageerror", lambda e: errs.append(str(e)[:160]))
        until(bb, PHOTO_ON, timeout=10000)
        kept(bb); quiet(bb)
        bb.evaluate(BIN)
        until(bb, "() => !photoAttached()", timeout=8000)
        quiet(bb)
        taken = bb.evaluate("() => padBytes.sweep(false)")
        bb.wait_for_timeout(400)
        there = "pad:photo:" + mat["id"] in a.evaluate(PAD_KEYS)
        ink(a, 60); kept(a)
        reopen(a)
        until(a, PHOTO_ON, timeout=8000)
        after = {"photo": a.evaluate(PHOTO_ON), "rgb": a.evaluate(PHOTO_RGB), "asked for again": a.evaluate("() => !!pendingPhotoMeta")}
        check("a photo attached yesterday, its drawing open in two tabs, and one of them removes it: the other tab still shows it,"
              " so its bytes are not taken (\"what is let go stays a day\" counted the day from when it was attached, and they"
              " went at once); that tab draws on, loads again, and has its photo (red), nothing asked for again",
              there and after == {"photo": True, "rgb": after["rgb"], "asked for again": False} and near(after["rgb"], RED),
              json.dumps({"the sweep in the tab that removed it took": taken, "still in the store": there, "the other tab after a reload": after}))
        ctx.close()
        # THE SAME, AND THE TAB THAT STILL HOLDS IT ANSWERS NOTHING (asleep in the background, or busy): it is still there.
        ctx = b.new_context()
        a = open_pad(ctx)
        a.on("pageerror", lambda e: errs.append(str(e)[:160]))
        ink(a, -120); add_photo(a, "a.png", RED); kept(a); quiet(a)
        key = a.evaluate("() => 'pad:photo:' + _mediaId.photo")
        bb = open_pad(ctx)
        bb.on("pageerror", lambda e: errs.append(str(e)[:160]))
        until(bb, PHOTO_ON, timeout=10000)
        kept(bb); quiet(bb)
        bb.evaluate(BIN)
        until(bb, "() => !photoAttached()", timeout=8000)
        quiet(bb)
        unanswering(a)
        bb.wait_for_timeout(150)
        taken = bb.evaluate("() => padBytes.sweep(false)")
        bb.wait_for_timeout(400)
        a.evaluate("1")                 # (waits for it to be back)
        there = key in bb.evaluate(PAD_KEYS)
        check("...and when the tab that still shows it answers nothing just then (asleep, or busy): its bytes are still not taken"
              " (nobody answering the roll call was read as nobody being there)",
              there, json.dumps({"the sweep took": taken, "still in the store": there}))
        # ...AND ONCE THAT TAB HAS GONE, with nothing new of its own to write, nobody names the photo and nobody holds it.
        a.goto(BASE + "/api/skribls")
        taken = bb.evaluate("() => padBytes.sweep(false)")
        check("...and once that tab has gone, nothing names the photo and nobody holds it: the sweep takes its bytes at once",
              key in taken and key not in bb.evaluate(PAD_KEYS), json.dumps({"the sweep took": taken, "in the store": bb.evaluate(PAD_KEYS)}))
        check("what another tab holds: no page errors", not errs, "; ".join(errs[:2]))
        ctx.close()

    # ---------------------------------------------------------------------------------------------------------
    if part(13):
        print("\nOWNBYTES 13 — a refused pick, at its edges")
        ctx = b.new_context()
        ctx.add_init_script(DECODES)
        pg = open_pad(ctx)
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:160]))
        ink(pg); add_photo(pg, "a.png", RED); kept(pg); quiet(pg)
        x = pg.evaluate("() => _mediaId.photo")
        NAMES = """(k) => { const m = (JSON.parse(localStorage.getItem(k)) || {}).photoMeta || null; if (!m) return { names: null, bytes: null };
          return SkriblDraftStore.get('pad:photo:' + m.id).then((r) => ({ names: [m.name, m.id || null], bytes: r ? r.name : null }), () => ({ names: [m.name, m.id || null], bytes: 'unread' })); }"""
        # THE EDITOR STILL LOOKING AT A PICK (it asks the browser to open the file first: a second and a half here). A
        # copy written in that moment names one file: the name and the key are the same file's.
        pg.evaluate("() => sessionStorage.setItem('__slowDecode', '1500')")
        pg.set_input_files("#photoInput", {"name": "second.png", "mimeType": "image/png", "buffer": png(BLUE)})
        pg.wait_for_timeout(350)
        looking = pg.evaluate("() => photoBgImg._fileName")
        pg.evaluate("() => flushPadDraft()")
        during = pg.evaluate(NAMES, KEY)
        until(pg, "() => photoBgImg._fileName === 'second.png'", timeout=8000)
        pg.evaluate("() => sessionStorage.removeItem('__slowDecode')")
        kept(pg); quiet(pg)
        after = pg.evaluate(NAMES, KEY)
        check("a photo picked over another, the editor still looking at it: a copy written in that moment names the photo the page"
              " still shows, by its name AND its key (it named the old photo's name with the new file's key, which leads to no"
              " photo at all); and once the editor has taken the new one, the copy names that, name and key",
              looking == "a.png" and during["names"] == ["a.png", x] and during["bytes"] == "a.png"
              and bool(after["names"]) and after["names"][0] == "second.png" and after["bytes"] == "second.png" and after["names"][1] != x,
              json.dumps({"while it looked": during, "after": after}))
        ctx.close()

        def with_photo():
            """A page of its own for each row: a drawing over a photo (blue, second.png), kept, and its key."""
            ctx = b.new_context()
            ctx.add_init_script(DECODES)
            pg = open_pad(ctx)
            pg.on("pageerror", lambda e: errs.append(str(e)[:160]))
            ink(pg); add_photo(pg, "second.png", BLUE); kept(pg); quiet(pg)
            return ctx, pg, pg.evaluate("() => _mediaId.photo")

        # A PICK MADE WHILE THE PHOTO IS STILL COMING BACK, AND REFUSED. A reload, the photo's own file a second and a
        # half in the opening; a file that is no picture is picked meanwhile and refused. The drawing still has its photo.
        ctx, pg, y = with_photo()
        pg.evaluate("() => sessionStorage.setItem('__slowDecode', '1500')")
        reopen(pg)
        coming = until(pg, "() => !_restoring.photo && !photoAttached() && (!!_inFlight.photo || !!pendingPhotoMeta)", timeout=8000)
        pg.set_input_files("#photoInput", {"name": "notes.txt", "mimeType": "text/plain", "buffer": b"not a picture"})
        pg.evaluate("() => sessionStorage.removeItem('__slowDecode')")
        pg.wait_for_timeout(2600)
        ink(pg, 30)
        until(pg, "() => durableRev === draftRev", timeout=8000)
        named = pg.evaluate(NAMES, KEY)
        reopen(pg)
        until(pg, PHOTO_ON, timeout=8000)
        back = {"photo": pg.evaluate(PHOTO_ON), "rgb": pg.evaluate(PHOTO_RGB)}
        check("a file that is no picture, picked while the drawing's own photo is still coming back, and refused: the copy written"
              " after still names the drawing's photo and its key (it named no photo: the pick had taken the photo's place and"
              " the refusal put nothing back), and a reload has it (blue)",
              coming and bool(y) and named["names"] == ["second.png", y] and back["photo"] is True and near(back["rgb"], BLUE),
              json.dumps({"it was still coming back": coming, "the copy names": named, "after a reload": back}))
        ctx.close()
        # THE COLD READ'S OWN STEPS. The photo's bytes are in the store; this once the browser cannot open them, and the
        # Pad asks for the photo again. The person picks, by mistake, a file with a picture's name that is no picture.
        # It is refused. The drawing's photo is still the one in the store, and the sweep has nothing of it to take.
        ctx, pg, y = with_photo()
        pg.evaluate("() => sessionStorage.setItem('__failDecode', '1')")
        reopen(pg)
        until(pg, "() => !!pendingPhotoMeta && !_restoring.photo", timeout=19000)
        asked = pg.evaluate("() => ({ asked: !!pendingPhotoMeta, id: pendingPhotoMeta && pendingPhotoMeta.id })")
        pg.set_input_files("#photoInput", {"name": "b.png", "mimeType": "image/png", "buffer": b"\x89PNG\r\n\x1a\n" + b"no picture here" * 8})
        pg.wait_for_timeout(2500)
        ink(pg, 60)
        until(pg, "() => durableRev === draftRev", timeout=8000)
        pg.wait_for_timeout(300)
        named = pg.evaluate(NAMES, KEY)
        pg.evaluate("() => padBytes.sweep(false)")
        keys = pg.evaluate(PAD_KEYS)
        reopen(pg)
        until(pg, PHOTO_ON, timeout=19000)
        back = {"photo": pg.evaluate(PHOTO_ON), "rgb": pg.evaluate(PHOTO_RGB), "asked for again": pg.evaluate("() => !!pendingPhotoMeta")}
        check("a photo the browser could not open this once (its bytes are in the store), asked for again, and a file that is no"
              " picture picked for it by mistake: refused, and the copy written after still names the drawing's own photo and"
              " its key (it named the refused file's); the sweep leaves that photo's bytes and takes the refused file's; and a"
              " reload has the photo (blue), nothing asked for again",
              asked == {"asked": True, "id": y} and named["names"] == ["second.png", y] and named["bytes"] == "second.png"
              and keys == ["pad:photo:" + str(y)] and back == {"photo": True, "rgb": back["rgb"], "asked for again": False} and near(back["rgb"], BLUE),
              json.dumps({"asked for": asked, "the copy names": named, "in the store after the sweep": keys, "after a reload": back}))
        check("a refused pick, at its edges: no page errors", not errs, "; ".join(errs[:2]))
        ctx.close()

    # ---------------------------------------------------------------------------------------------------------
    if part(14):
        print("\nOWNBYTES 14 — a post's own Pad takes nothing of the Pad's drawing")
        ctx = b.new_context()
        pg = open_pad(ctx)
        ink(pg); add_photo(pg, "a.png", RED); add_song(pg, "song.wav", 0.4); kept(pg); quiet(pg)
        old = pg.evaluate(TAKE_OLD, KEY)
        ctx.close()
        ctx = b.new_context()
        o = old_page(ctx)               # a Pad drawing from before the keys: its photo and its song under the old one keys
        o.evaluate(LAY_OLD, old)
        o.close()
        c = open_pad(ctx, "/skribl-pad?compose=1")
        errs = []
        c.on("pageerror", lambda e: errs.append(str(e)[:160]))
        add_photo(c, "other.png", BLUE)
        c.evaluate(BIN)
        until(c, "() => !photoAttached()", timeout=8000)
        add_song(c, "other.wav", 0.9)
        c.evaluate("() => { const bin = document.getElementById('musicRemove'); bin.click(); bin.click(); }")
        until(c, "() => !(audioEl && audioEl._fileName)", timeout=8000)
        c.wait_for_timeout(500)
        keys = c.evaluate(PAD_KEYS)
        c.close()
        t = open_pad(ctx)
        t.on("pageerror", lambda e: errs.append(str(e)[:160]))
        got = shown(t)
        check("a photo and a song added and taken off again in a post's own Pad (compose): the Pad's own drawing, kept from before"
              " the keys, still has its photo and its song in the store (the post's bin deleted them), and the Pad opens it over"
              " its photo (red) with its song (0.4 s), nothing asked for again",
              "pad:photo" in keys and "pad:music" in keys and got["photo"] is True and near(got["rgb"], RED) and got["song"] == 0.4
              and got["asked for again"] == [False, False],
              json.dumps({"in the store after the post's Pad": keys, "the Pad": got}))
        check("a post's own Pad: no page errors", not errs, "; ".join(errs[:2]))
        ctx.close()

    # ---------------------------------------------------------------------------------------------------------
    if part(15):
        print("\nOWNBYTES 15 — a holder asks, and what it is told")
        # THE CLOCK SET BACK (begun here, ended at the foot of this section, more than half a minute on): the asking
        # is spaced by time that only goes forward.
        cctx = b.new_context()
        cpg = open_pad(cctx)
        cerrs = []
        cpg.on("pageerror", lambda e: cerrs.append(str(e)[:160]))
        ink(cpg); add_photo(cpg, "a.png", RED); kept(cpg); quiet(cpg)
        ckey = cpg.evaluate("() => 'pad:photo:' + _mediaId.photo")
        cpg.evaluate(ASK_NEXT)
        ink(cpg, 40); kept(cpg)          # a save, and with it an asking: the next is half a minute off
        cpg.wait_for_timeout(600)
        cpg.evaluate("() => { const real = Date.now.bind(Date); Date.now = () => real() - 3600 * 1000; }")   # the clock goes back an hour
        import time as _time
        clock_from = _time.monotonic()

        # A STORE THAT DOES NOT ANSWER IS "COULD NOT ASK", NEVER "NOT THERE".
        ctx = b.new_context()
        ctx.add_init_script(GATES)
        pg = open_pad(ctx)
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:160]))
        ink(pg); add_photo(pg, "a.png", RED); kept(pg); quiet(pg)
        key = pg.evaluate("() => 'pad:photo:' + _mediaId.photo")
        pg.evaluate("() => window.__refuse({ broken: true })")
        pg.evaluate(ASK_NEXT)
        ink(pg, 50)
        until(pg, "() => durableRev === draftRev", timeout=8000)
        pg.wait_for_timeout(900)
        told = {"photo": pg.evaluate("() => mediaDraft.photo"), "pill": pg.evaluate(PILL), "safe to leave": pg.evaluate("() => draftIsDurable()")}
        pg.evaluate("() => window.__refuse({})")
        there = key in pg.evaluate(PAD_KEYS)
        check("a photo safely kept, and a store that does not answer when the holder asks whether its bytes are there: \"could not"
              " ask\" is not \"not there\". The photo is still called kept, the pill is not amber, the drawing is safe to leave"
              " (it read the store's silence as the bytes being gone, tried to write them again, failed, and said \"Saved"
              " without media\" over a photo that was there all along)",
              there and told["photo"] == "durable" and not (told["pill"] or {}).get("amber") and told["safe to leave"] is True,
              json.dumps({"in the store all along": there, "told": told}))
        check("a store that does not answer: no page errors", not errs, "; ".join(errs[:2]))
        ctx.close()

        # ...THE CLOCK ROW'S END. More than half a minute of real time has gone by; the page's own clock says an hour
        # less than it did. The photo's bytes are deleted under the page, it saves, and it finds them gone.
        wait = 31.5 - (_time.monotonic() - clock_from)
        if wait > 0:
            cpg.wait_for_timeout(int(wait * 1000))
        cpg.evaluate("(k) => SkriblDraftStore.del(k)", ckey)
        ink(cpg, 80); kept(cpg)
        back = False
        for _ in range(24):
            if ckey in cpg.evaluate(PAD_KEYS):
                back = True
                break
            cpg.wait_for_timeout(250)
        check("the clock set back an hour (a phone that corrects its time, a traveller): half a minute on, a save still asks whether"
              " the photo's bytes are there, finds them gone and writes them again (the half minute was counted on the clock"
              " that went back, and the page never asked again)",
              back, json.dumps({"key": ckey, "in the store": cpg.evaluate(PAD_KEYS)}))
        check("the clock set back: no page errors", not cerrs, "; ".join(cerrs[:2]))
        cctx.close()

    # ---------------------------------------------------------------------------------------------------------
    if part(16):
        print("\nOWNBYTES 16 — a copy from before, by itself; and the version before put back")
        ctx = b.new_context()
        pg = open_pad(ctx)
        ink(pg); add_photo(pg, "image.png", RED); kept(pg); quiet(pg)
        old = pg.evaluate(TAKE_OLD, KEY)
        ctx.close()
        RGB_UNDER = """(key) => SkriblDraftStore.get(key).then((r) => { if (!(r && r.blob)) return null; return createImageBitmap(r.blob).then((bm) => {
          const c = document.createElement('canvas'); c.width = c.height = 2; const x = c.getContext('2d'); x.drawImage(bm, 0, 0, 2, 2);
          return { name: r.name, rgb: [...x.getImageData(0, 0, 1, 1).data].slice(0, 3) }; }); })"""
        ctx = b.new_context()
        o = old_page(ctx)
        o.evaluate(LAY_OLD, old)
        o.close()
        pg = open_pad(ctx)
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:160]))
        until(pg, PHOTO_ON, timeout=10000)
        # NOTHING IS DRAWN. The photo is given a key of its own behind everything, and the copy names it by itself.
        named = None
        for _ in range(48):
            named = ((pg.evaluate(STATE, KEY)["slot"] or {}).get("photo") or [None, None])[1]
            if named:
                break
            pg.wait_for_timeout(250)
        check("a copy from before the keys, opened and left alone (nothing drawn): its photo is given a key of its own and the copy"
              " names it by itself, a few seconds on (it was named \"from the next save\", and nothing made one: a page closed"
              " then left a copy that led only to the old one key)",
              bool(named) and "pad:photo:" + str(named) in pg.evaluate(PAD_KEYS), json.dumps({"the copy names": named, "in the store": pg.evaluate(PAD_KEYS)}))
        # THE PHOTO IS CHANGED FOR ANOTHER OF THE SAME NAME (a phone's photos are named alike), and then THE VERSION
        # BEFORE IS PUT BACK. That code takes whatever is under the old one key when its name is the copy's. So what is
        # there must be this drawing's photo, or nothing (it then asks for the photo by name): never the one before.
        pg.evaluate(BIN)
        until(pg, "() => !photoAttached()", timeout=8000)
        add_photo(pg, "image.png", BLUE)
        kept(pg); quiet(pg)
        under = "unasked"
        for _ in range(40):                     # the page tidies by itself, five seconds after a photo is let go
            under = pg.evaluate(RGB_UNDER, "pad:photo")
            if under is None or near(under.get("rgb"), BLUE):
                break
            pg.wait_for_timeout(250)
        copy = (pg.evaluate(STATE, KEY)["slot"] or {}).get("photo")
        check("...the photo changed for another of the same name, and then the version before put back: under the old one key,"
              " which that code takes by name alone, there is this drawing's photo or nothing, never the photo before (it lay"
              " there until the Pad was next opened, and the version before would have drawn it under this drawing)",
              bool(copy) and copy[0] == "image.png" and (under is None or near(under.get("rgb"), BLUE)),
              json.dumps({"the copy names": copy, "under the old one key": under}))
        check("a copy from before, by itself: no page errors", not errs, "; ".join(errs[:2]))
        ctx.close()

        # THE VERSION BEFORE PUT BACK, AND A PAPER MADE SINCE. That code opens this code's copy, and its first save
        # writes the copy again with the paper and WITHOUT the key the paper's bytes are under (it knows of none).
        # Then this code again: the paper is found among the papers kept, by its own bytes, and is the drawing's still.
        ctx = b.new_context()
        pg = open_pad(ctx)
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:160]))
        ink(pg); new_paper(pg, RED)
        until(pg, WRAP_NAMED, arg=KEY, timeout=15000)
        kept(pg); quiet(pg)
        made = pg.evaluate(PAPER_IS)
        text = pg.evaluate("(k) => { const d = JSON.parse(localStorage.getItem(k)); delete d.wrap.id; return JSON.stringify(d); }", KEY)
        pg.goto(BASE + "/api/skribls")
        pg.evaluate("([k, t]) => { localStorage.setItem(k, t); localStorage.removeItem(k + ':owner'); }", [KEY, text])
        pg.close()
        t = open_pad(ctx)
        t.on("pageerror", lambda e: errs.append(str(e)[:160]))
        until(t, PAPER_IS, timeout=8000)
        first = t.evaluate(PAPER_IS)
        ink(t, 50); kept(t); quiet(t)
        t.evaluate("() => padBytes.sweep(true)")
        reopen(t)
        until(t, PAPER_IS, timeout=8000)
        check("the version before put back over a drawing wrapped in a paper made since, and then this one again: the copy that"
              " code wrote names the paper and no key, and the paper is found among the papers kept and laid back (it was"
              " asked for under the old one key, not found, and its bytes swept); and it is still there after a save, a sweep"
              " and a reload",
              bool(made) and first == made and t.evaluate(PAPER_IS) == made,
              json.dumps({"made": made, "as this code opened it again": first, "after a save, a sweep and a reload": t.evaluate(PAPER_IS)}))
        check("the version before put back: no page errors", not errs, "; ".join(errs[:2]))
        ctx.close()

    b.close()

passed = sum(1 for ok, _ in results if ok)
bad = [name for ok, name in results if not ok]
print("\n" + "=" * 62)
print(f"{passed}/{len(results)} passed" + ("" if not bad else "\nFAILURES:\n  - " + "\n  - ".join(bad)))
sys.exit(1 if bad else 0)
