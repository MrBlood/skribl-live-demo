#!/usr/bin/env python3
"""WATERCOLOR BRINGS ITS PAPER (the owner, Dec 22: "When I started up, went to draw and
couldn't see anything, noticed it was set on watercolor with dark color?", and "Yes" to A,
https://claude.ai/artifact/9UoiW4dWUGESUVMrhSbDJp). Its paint is see-through, so on the dark
canvas a line is all but gone. What it holds, on the Pad and on Flip:

  open   THE PAGE OPENS ON PAPER, in the dark theme too, with Watercolor the brush kept: the
         canvas is never painted in another ground, from the first frame, nor its edge and
         words in the dark one's. With the Pen kept it is the dark canvas, as before.
  pick   THE BRUSH PICKED turns a blank canvas to Paper, and putting it down turns it back,
         gliding (at once under Reduce Motion); the theme still moves a blank one otherwise.
  left   LEFT ALONE: a canvas drawn on, one whose colour was picked by hand (even the one it
         already had), a draft brought back, a drawing opened over it, a photo on it, words typed
         and not yet written, and her paper under a draw-back.
  back   WHAT UNDO AND REDO BRING BACK is on the ground it was on: a line undone on the dark
         canvas, Paper brought, Redo; a cleared drawing and Undo clear; and paint drawn since
         stays on its Paper.
  new    NEW SKRIBL with Watercolor in the hand is Paper; an untouched one is still "a fresh one".
  comes  A DRAWING ON ITS WAY IN brings its own: a draft the address asks for, one a host holds
         and one already posted are waited for on the theme's canvas. The letter sheet draws
         with the pen.
  pen    THE PEN BUTTON WEARS THE PAINT: each paint pressed in the drawer, two mixed, clear
         water; the pen's own colour again with the Pen.

WATERPAPER_PART=<part>[,<part>] runs those alone."""
import base64
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(ROOT))
from assertions import make_check  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

BASE = os.environ.get("SKRIBL_BASE", "http://127.0.0.1:5001")
ONLY = {x.strip() for x in os.environ.get("WATERPAPER_PART", "").split(",") if x.strip()}
results = []
check = make_check(results)
errs = []


def part(x):
    return not ONLY or x in ONLY


if ONLY:
    print(f"WATERPAPER_PART={','.join(sorted(ONLY))}: part of the suite, not its run")

PAPER, DARK, NAVY = "#f6f2ea", "#0d0f14", "#1b2a4e"
# A picture 8 across: a photo on the canvas.
PHOTO = {"name": "p.png", "mimeType": "image/png", "buffer": base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAgAAAAICAIAAABLbSncAAAAFElEQVR4nGOM6jnBgA0wYRUdtBIAUz0Bvr3yAr8AAAAASUVORK5CYII=")}
HAS_PHOTO = "() => !!(document.getElementById('pad') ? bgImage : photoBg)"
RGB = {PAPER: "rgb(246, 242, 234)", DARK: "rgb(13, 15, 20)"}
PHONE = dict(viewport={"width": 402, "height": 874}, device_scale_factor=2, is_mobile=True, has_touch=True)
EDITORS = (("Pad", "/skribl-pad", "undoBtn", "redoBtn"), ("Flip", "/flip", "undo", "redo"))
EL = "(document.querySelector('.canvas-wrap') || document.getElementById('pad'))"
# Each ground the canvas is painted in while it shows, with the light canvas's mark (its edge and its words' ink), from
# the first frame; nothing is said of a frame it is not shown in.
FRAMES = """(() => { window.__g = []; const see = () => { const e = %s, lit = document.querySelector('.canvas-wrap') || document.getElementById('zoomLayer');
  if (e && lit) { const c = getComputedStyle(e); if (c.visibility !== 'hidden') { const v = c.backgroundColor + (lit.classList.contains('light-bg') ? ' light' : ' dark');
    if (__g[__g.length - 1] !== v) __g.push(v); } } requestAnimationFrame(see); }; requestAnimationFrame(see); })();""" % EL
INFO = "() => ({ kept: bgColor.toLowerCase(), painted: getComputedStyle(%s).backgroundColor, lit: ((document.querySelector('#bgGroup .bg-swatch.active') || {dataset: {}}).dataset.bg || '').toLowerCase() })" % EL
READY = "() => window.__skriblBoot && window.SkriblCanvasGround && typeof bgColor === 'string'"


def on(st, ground):
    return st["kept"] == ground and st["painted"] == RGB[ground] and st["lit"] == ground


def fresh(b, brush=None, theme="dark", **kw):
    ctx = b.new_context(**{**PHONE, "color_scheme": theme, **kw})
    ctx.add_init_script("try { if (!localStorage.getItem('skribl_hints_seen_v1')) localStorage.setItem('skribl_hints_seen_v1', '1'); } catch (e) {}")
    if brush:
        ctx.add_init_script("try { if (!sessionStorage.getItem('wp')) { sessionStorage.setItem('wp', '1'); localStorage.setItem('skribl_brush', '%s'); } } catch (e) {}" % brush)
    ctx.add_init_script(FRAMES)
    pg = ctx.new_page()
    pg.on("pageerror", lambda e: errs.append(str(e)))
    return ctx, pg


def go(pg, path):
    pg.goto(BASE + path)
    pg.wait_for_function(READY, timeout=15000)
    pg.evaluate("() => { if (window.SkriblHints && SkriblHints.hide) SkriblHints.hide(); }")
    pg.wait_for_timeout(350)


def pick(pg, brush, settle=400):
    pg.evaluate("(n) => document.querySelector('[data-brush=\"' + n + '\"]').click()", brush)
    pg.wait_for_timeout(settle)


def draw(pg, dy=0.0):
    x, y, w, h = pg.evaluate("() => { const r = (document.getElementById('canvas') || document.getElementById('pad')).getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }")
    pg.mouse.move(x + w * .3, y + h * (.72 + dy))
    pg.mouse.down()
    for i in range(7):
        pg.mouse.move(x + w * (.3 + .06 * i), y + h * (.72 + dy) + i)
    pg.mouse.up()
    pg.wait_for_timeout(200)


def press(pg, el):
    pg.evaluate("(k) => document.getElementById(k).click()", el)
    pg.wait_for_timeout(160)


with sync_playwright() as p:
    b = p.chromium.launch()

    # ------------------------------------------------------------------ open
    if part("open"):
        print("\nTHE PAGE OPENS ON PAPER WITH WATERCOLOR KEPT")
        for label, path, _u, _r in EDITORS:
            for theme in ("dark", "light"):
                ctx, pg = fresh(b, "watercolor", theme)
                go(pg, path)
                st, seen = pg.evaluate(INFO), pg.evaluate("() => __g")
                row = pg.evaluate("() => [...document.querySelectorAll('[data-paper-pick] [data-paper]')].filter(e => e.getAttribute('aria-pressed') === 'true').map(e => e.getAttribute('data-paper').toLowerCase())")
                check(f"{label}, {theme}: with Watercolor kept it opens on Paper, painted, lit in the drawer and in the empty canvas's row, "
                      "and is never painted in anything else, its edge and its words the light canvas's, from the first frame",
                      on(st, PAPER) and seen == [RGB[PAPER] + " light"] and row == [PAPER], json.dumps([st, seen, row]))
                ctx.close()
            ctx, pg = fresh(b, "ink")
            go(pg, path)
            st, seen = pg.evaluate(INFO), pg.evaluate("() => __g")
            check(f"{label}, dark: with another brush kept it is the dark canvas from the first frame, as before",
                  on(st, DARK) and seen[-1] == RGB[DARK] + " dark" and not any(RGB[PAPER] in s for s in seen), json.dumps([st, seen]))
            ctx.close()

    # ------------------------------------------------------------------ pick
    if part("pick"):
        print("\nTHE BRUSH PICKED, AND PUT DOWN")
        for label, path, _u, _r in EDITORS:
            ctx, pg = fresh(b)
            go(pg, path)
            a = pg.evaluate(INFO)
            # Under way two frames on, asked in a page that reads nothing of it before (a check of motion must not help it).
            moving = pg.evaluate("""() => new Promise(done => { document.querySelector('[data-brush="watercolor"]').click();
              requestAnimationFrame(() => requestAnimationFrame(() => done(%s.getAnimations().some(a => a.playState === 'running' && a.effect.getKeyframes().some(k => 'backgroundColor' in k))))); })""" % EL)
            pg.wait_for_timeout(420)
            st = pg.evaluate(INFO)
            check(f"{label}, dark: Watercolor picked on a blank canvas turns it to Paper, gliding", on(a, DARK) and on(st, PAPER) and moving, json.dumps([a, st, moving]))
            pg.evaluate("() => { __g.length = 0; }")
            pick(pg, "ink")
            st, seen = pg.evaluate(INFO), pg.evaluate("() => __g")
            between = [s for s in seen if RGB[PAPER] not in s and RGB[DARK] not in s]
            check(f"{label}, dark: ...and another brush turns it back, through the colours between", on(st, DARK) and len(between) >= 3, json.dumps([st, len(between), seen[:4]]))
            pick(pg, "watercolor")
            pg.evaluate("() => SkriblTheme.set('light')")
            light = pg.evaluate(INFO)
            pg.evaluate("() => SkriblTheme.set('dark')")
            dark = pg.evaluate(INFO)
            pick(pg, "pen")
            pen = pg.evaluate(INFO)
            pg.evaluate("() => SkriblTheme.set('light')")
            follows = pg.evaluate(INFO)
            check(f"{label}: with Watercolor in the hand it stays Paper through light and dark; with the Pen it follows the theme, as before",
                  on(light, PAPER) and on(dark, PAPER) and on(pen, DARK) and on(follows, PAPER), json.dumps([light, dark, pen, follows]))
            ctx.close()
            ctx, pg = fresh(b, reduced_motion="reduce")
            go(pg, path)
            pg.evaluate("() => { __g.length = 0; }")
            pick(pg, "watercolor")
            st, seen = pg.evaluate(INFO), pg.evaluate("() => __g.map(s => s.replace(/ (light|dark)$/, ''))")
            check(f"{label}: under Reduce Motion it is Paper at once", on(st, PAPER) and set(seen) <= {RGB[DARK], RGB[PAPER]}, json.dumps([st, seen]))
            ctx.close()
        # A FACE'S PHOTO IS A GUIDE to trace, never part of the face (editor_face.js): nothing is drawn yet.
        ctx, pg = fresh(b)
        go(pg, "/skribl-pad?compose=1&face=1")
        pg.set_input_files("#photoInput", PHOTO)
        pg.wait_for_function(HAS_PHOTO, timeout=10000)
        pick(pg, "watercolor")
        st = pg.evaluate(INFO)
        check("Pad: a face with a photo to trace and no line yet is Paper with Watercolor: the photo is a guide, not the face", st["kept"] == PAPER, json.dumps(st))
        ctx.close()

    # ------------------------------------------------------------------ left
    if part("left"):
        print("\nLEFT ALONE")
        STORED = "() => { const r = localStorage.getItem(AUTOSAVE_KEY); if (!r) return false; const d = JSON.parse(r); return !!((d.strokes && d.strokes.length) || (d.frames && d.frames.some(f => f.strokes && f.strokes.length))); }"
        for label, path, undo, redo in EDITORS:
            ctx, pg = fresh(b)
            go(pg, path)
            draw(pg)
            pick(pg, "watercolor")
            st = pg.evaluate(INFO)
            check(f"{label}: a canvas with a line on it stays as it is when Watercolor is picked", on(st, DARK), json.dumps(st))
            pg.wait_for_function(STORED, timeout=10000)
            go(pg, path)
            st, seen = pg.evaluate(INFO), pg.evaluate("() => __g")
            check(f"{label}: ...and opened again, that draft is on its own dark canvas, never on Paper on the way",
                  on(st, DARK) and not any(RGB[PAPER] in s for s in seen) and pg.evaluate("() => SkriblBrush.name()") == "watercolor", json.dumps([st, seen]))
            ctx.close()
            for hand in (DARK, "#1a1c22"):
                ctx, pg = fresh(b)
                go(pg, path)
                there = pg.evaluate("(c) => { const s = document.querySelector('#bgGroup .bg-swatch[data-bg=\"' + c + '\"]'); if (s) { s.click(); return true; } const i = document.getElementById('customBgInput'); i.value = c; i.dispatchEvent(new Event('input', { bubbles: true })); return true; }", hand)
                pick(pg, "watercolor")
                st = pg.evaluate(INFO)
                check(f"{label}: a dark colour picked by hand ({'the one it had' if hand == DARK else 'one of their own'}) stays under Watercolor",
                      there and st["kept"] == hand, json.dumps(st))
                ctx.close()
            ctx, pg = fresh(b)
            go(pg, path)
            words = pg.evaluate("() => { if (!window.SkriblText || !SkriblText.words) return null; const was = SkriblText.words; SkriblText.words = () => 'hello'; document.querySelector('[data-brush=\"watercolor\"]').click(); SkriblText.words = was; return bgColor.toLowerCase(); }")
            check(f"{label}: words typed and not yet written keep the canvas they were typed on", words == DARK, str(words))
            ctx.close()
            ctx, pg = fresh(b)
            go(pg, path)
            pg.set_input_files("#photoInput" if label == "Pad" else "#imageInput", PHOTO)
            pg.wait_for_function(HAS_PHOTO, timeout=10000)
            pick(pg, "watercolor")
            st = pg.evaluate(INFO)
            check(f"{label}: a canvas with a photo on it keeps its colour", st["kept"] == DARK, json.dumps(st))
            ctx.close()
            # A DRAWING OPENED HERE (a saved draft, a backup) is on its own colour, and it stays on it when it is cleared
            # or undone to nothing, whatever this canvas was given before.
            ctx, pg = fresh(b)
            go(pg, path)
            draw(pg)
            pg.evaluate("(c) => { const i = document.getElementById('customBgInput'); i.value = c; i.dispatchEvent(new Event('input', { bubbles: true })); }", NAVY)
            doc = pg.evaluate("() => JSON.parse(JSON.stringify(document.getElementById('pad') ? serializeFlip() : serializeSkribl()))")
            ctx.close()
            ctx, pg = fresh(b)
            go(pg, path)
            draw(pg)
            press(pg, undo)
            pick(pg, "watercolor")
            press(pg, redo)                                  # dark again, the blank one's last ground Paper
            pg.evaluate("() => { if (typeof recording !== 'undefined' && recording) document.getElementById('recordBtn').click(); }")
            pg.wait_for_timeout(300)
            pg.evaluate("(d) => document.getElementById('pad') ? applyFlipDraftObject(d) : loadSkribl(d)", doc)
            pg.wait_for_timeout(500)
            opened = pg.evaluate(INFO)["kept"]
            pg.evaluate("() => document.getElementById('pad') ? clearAllPages() : clearCanvas()")
            pg.wait_for_timeout(200)
            pick(pg, "ink")
            pick(pg, "watercolor")
            cleared = pg.evaluate(INFO)["kept"]
            draw(pg)
            press(pg, undo)
            undone = pg.evaluate(INFO)["kept"]
            check(f"{label}: a drawing opened over it keeps its own colour, cleared, and undone to nothing", [opened, cleared, undone] == [NAVY] * 3, json.dumps([opened, cleared, undone]))
            ctx.close()
            # HER PAPER, UNDER A DRAW-BACK: dark, as the canvas under it was.
            ctx, pg = fresh(b)
            go(pg, path + "?compose=1")
            took = pg.evaluate("""([d]) => { const pts = []; for (let i = 0; i < 12; i++) pts.push({ x: 200 + i * 14, y: 260 + (i % 3) * 9, color: '#ffffff', size: 6, t: i * 40, start: i === 0 });
              const fr = { strokes: pts, strokeGroups: [12], background: { color: d }, photo: null, music: null, holdMs: 200 };
              return SkriblDrawBack.take({ first: 'Ana', payload: { version: 2, schemaVersion: 2, playbackMode: document.getElementById('pad') ? 'sequence' : 'replay', fps: document.getElementById('pad') ? 5 : null, canvasSize: { cssWidth: 816, cssHeight: 612 }, frames: [fr] } }); }""", [DARK])
            pg.wait_for_timeout(250)
            pick(pg, "watercolor")
            st = pg.evaluate(INFO)
            check(f"{label}: drawing back, her paper is hers: Watercolor never moves it", took is True and st["kept"] == DARK and st["painted"] == RGB[DARK], json.dumps([took, st]))
            ctx.close()

    # ------------------------------------------------------------------ back
    if part("back"):
        print("\nWHAT UNDO AND REDO BRING BACK")
        for label, path, undo, redo in EDITORS:
            ctx, pg = fresh(b)
            go(pg, path)
            draw(pg)
            press(pg, undo)
            blank = pg.evaluate(INFO)
            pick(pg, "watercolor")
            paper = pg.evaluate(INFO)
            press(pg, redo)
            again = pg.evaluate(INFO)
            press(pg, undo)
            empty = pg.evaluate(INFO)
            check(f"{label}: a line undone on the dark canvas, then Watercolor: Paper; Redo, and the line is on the dark it was drawn on; Undo, and it is Paper",
                  on(blank, DARK) and on(paper, PAPER) and on(again, DARK) and on(empty, PAPER), json.dumps([blank, paper, again, empty]))
            draw(pg)
            draw(pg, .06)
            press(pg, undo)
            one = pg.evaluate(INFO)
            press(pg, undo)
            none = pg.evaluate(INFO)
            press(pg, redo)
            press(pg, redo)
            both = pg.evaluate(INFO)
            check(f"{label}: ...and what is painted from there is on its Paper, through Undo and Redo", on(one, PAPER) and on(none, PAPER) and on(both, PAPER), json.dumps([one, none, both]))
            # The keys, as the buttons.
            pg.keyboard.press("Control+z")
            pg.keyboard.press("Control+z")
            pg.wait_for_timeout(150)
            pick(pg, "pen")
            pen = pg.evaluate(INFO)
            pg.keyboard.press("Control+y")
            pg.wait_for_timeout(150)
            keys = pg.evaluate(INFO)
            check(f"{label}: ...by the keys too: undone, the Pen's dark canvas, and redone on Paper", on(pen, DARK) and on(keys, PAPER), json.dumps([pen, keys]))
            ctx.close()
        ctx, pg = fresh(b)
        go(pg, "/skribl-pad")
        draw(pg)
        pg.evaluate("() => { if (recording) document.getElementById('recordBtn').click(); }")
        pg.wait_for_timeout(350)
        pg.evaluate("() => { const c = document.getElementById('clearDrawerBtn'); c.click(); c.click(); }")
        pg.wait_for_timeout(200)
        pick(pg, "watercolor")
        paper = pg.evaluate(INFO)
        press(pg, "clearUndoBtn")
        st, n = pg.evaluate(INFO), pg.evaluate("() => strokes.length")
        check("Pad: a drawing cleared on the dark canvas, then Watercolor: Paper; Undo clear, and it is back on the dark", on(paper, PAPER) and on(st, DARK) and n > 0, json.dumps([paper, st, n]))
        ctx.close()
        ctx, pg = fresh(b)
        go(pg, "/flip")
        draw(pg)
        pg.evaluate("() => clearAllPages()")
        pg.wait_for_timeout(200)
        pick(pg, "watercolor")
        paper = pg.evaluate(INFO)
        press(pg, "clearUndo")
        st, n = pg.evaluate(INFO), pg.evaluate("() => frames[0].strokes.length")
        check("Flip: its pages cleared on the dark canvas, then Watercolor: Paper; Undo clear, and they are back on the dark", on(paper, PAPER) and on(st, DARK) and n > 0, json.dumps([paper, st, n]))
        ctx.close()

    # ------------------------------------------------------------------ new
    if part("new"):
        print("\nNEW SKRIBL")
        for label, path, _u, _r in EDITORS:
            ctx, pg = fresh(b)
            go(pg, path)
            draw(pg)
            pick(pg, "watercolor")
            if label == "Pad":
                pg.evaluate("() => { if (recording) document.getElementById('recordBtn').click(); }")
                pg.wait_for_function("() => !recording", timeout=5000)
                pg.wait_for_timeout(300)
                press(pg, "menuBtn")
                pg.wait_for_timeout(300)
                press(pg, "clearMenuItem")
            else:
                press(pg, "miClearAll")
            pg.wait_for_timeout(500)
            st = pg.evaluate(INFO)
            check(f"{label}: New Skribl with Watercolor in the hand is on Paper", on(st, PAPER), json.dumps(st))
            ctx.close()
        ctx, pg = fresh(b, "watercolor")
        go(pg, "/skribl-pad")
        press(pg, "menuBtn")
        pg.wait_for_timeout(300)
        press(pg, "clearMenuItem")
        said = pg.evaluate("() => document.body.innerText.includes('Already a fresh one')")
        check("Pad: the Paper it brought is no work of anybody's: New Skribl on it says it is already a fresh one", said and on(pg.evaluate(INFO), PAPER), str(said))
        ctx.close()

    # ------------------------------------------------------------------ comes
    if part("comes"):
        print("\nA DRAWING ON ITS WAY IN")
        for label, path, _u, _r in EDITORS:
            ctx, pg = fresh(b, "watercolor")
            go(pg, path + "?draft=nothing-here")
            seen = pg.evaluate("() => __g")
            check(f"{label}: a draft the address asks for is waited for on the theme's canvas, never on Paper", bool(seen) and not any(RGB[PAPER] in s for s in seen), json.dumps(seen))
            # A HOST'S: its shape is said on the frame this page is in (lib/chromefit.js coming).
            pg.goto(BASE + "/how-it-works")
            got = {}
            for coming in ("816x612x1", ""):
                pg.evaluate("""([u, c]) => { document.querySelectorAll('iframe.wp').forEach(f => f.remove()); const f = document.createElement('iframe'); f.className = 'wp'; f.style.cssText = 'position:fixed;inset:0;width:402px;height:874px;z-index:99999';
                  if (c) f.setAttribute('data-skribl-coming', c); f.src = u; document.body.appendChild(f); }""", [path + "?compose=1", coming])
                fr = None
                for _ in range(60):
                    fr = next((f for f in pg.frames if "compose=1" in f.url), None)
                    if fr:
                        try:
                            if fr.evaluate(READY):
                                break
                        except Exception:  # noqa: BLE001 -- the frame is still being laid in
                            pass
                    pg.wait_for_timeout(100)
                pg.wait_for_timeout(350)
                got[coming or "nothing"] = fr.evaluate("() => __g")
            check(f"{label}: over a host's page, a drawing the host holds is waited for on the theme's canvas; a new one opens on Paper",
                  not any(RGB[PAPER] in s for s in got["816x612x1"]) and bool(got["816x612x1"]) and got["nothing"] == [RGB[PAPER] + " light"], json.dumps(got))
            ctx.close()
        # ONE ALREADY POSTED, opened to change its wrap (lib/rewrap.js; Edit, lib/reedit.js, is the same page's other address).
        for label, path, _u, _r in EDITORS:
            ctx, pg = fresh(b)
            go(pg, path)
            draw(pg)
            pg.evaluate("() => { if (typeof recording !== 'undefined' && recording) document.getElementById('recordBtn').click(); }")
            pg.wait_for_timeout(350)
            press(pg, "postBtn")
            pg.wait_for_selector("#postSheet", state="visible")
            pg.wait_for_timeout(400)
            with pg.expect_response(lambda q: q.request.method == "POST" and "/api/skribls" in q.url, timeout=30000) as got:
                press(pg, "postSubmitBtn")
            pid = got.value.json().get("id")
            # The author's own draft goes, at a page that writes none: with it there, the canvas would wait for that.
            pg.goto(BASE + "/gallery")
            pg.evaluate("() => { Object.keys(localStorage).filter(k => /^skribl([.]shape|_autosave|_flip_autosave)/.test(k)).forEach(k => localStorage.removeItem(k)); localStorage.setItem('skribl_brush', 'watercolor'); }")
            pg.goto(f"{BASE}{path}?wrap={pid}")
            pg.wait_for_function(READY, timeout=15000)
            pg.wait_for_timeout(1200)
            st, seen = pg.evaluate(INFO), pg.evaluate("() => __g")
            check(f"{label}: one already posted on the dark canvas, opened again, is never on Paper on the way", bool(pid) and st["kept"] == DARK and bool(seen) and not any(RGB[PAPER] in x for x in seen),
                  json.dumps([pid, st, seen]))
            ctx.close()
        ctx, pg = fresh(b, "watercolor")
        pg.goto(BASE + "/skribl-pad?letters=1")
        pg.wait_for_function(READY, timeout=15000)
        pg.wait_for_timeout(500)
        st = pg.evaluate(INFO)
        check("the letter sheet draws with the pen whichever brush was kept, so it is on the theme's canvas", st["kept"] == DARK, json.dumps(st))
        ctx.close()

    # ------------------------------------------------------------------ pen
    if part("pen"):
        print("\nTHE PEN BUTTON WEARS THE PAINT")
        # The line the button draws (its solid ink, not the nib's): the commonest whole colour on its canvas that is not the nib.
        INK = """() => new Promise(done => setTimeout(() => { const c = document.getElementById('penSwoosh'), x = c.getContext('2d'), d = x.getImageData(0, 0, Math.round(c.width * .42), c.height).data, n = {};
          for (let i = 0; i < d.length; i += 4) if (d[i + 3] === 255) { const k = '#' + [d[i], d[i + 1], d[i + 2]].map(v => v.toString(16).padStart(2, '0')).join(''); n[k] = (n[k] || 0) + 1; }
          done(Object.keys(n).sort((a, b) => n[b] - n[a])[0] || null); }, 90))"""
        for label, path, _u, _r in EDITORS:
            for theme in ("dark", "light"):
                ctx, pg = fresh(b, None, theme)
                go(pg, path)
                pen = pg.evaluate(INK)
                own = pg.evaluate("() => color.toLowerCase()")
                pick(pg, "watercolor")
                pg.evaluate("() => { strokeOpacity = 0.4; }")      # the pen's, which paint never uses
                got, want = [], []
                for paint in pg.evaluate("() => [...document.querySelectorAll('#paintGroup [data-paint]')].map(e => e.getAttribute('data-paint'))")[:4] + ["water"]:
                    pg.evaluate("(k) => document.querySelector('#paintGroup [data-paint=\"' + k + '\"]').click()", paint)
                    got.append(pg.evaluate(INK))
                    want.append("#8db4ec" if paint == "water" else pg.evaluate("(k) => SkriblWatercolor.hex(k, 0.7)", paint))
                check(f"{label}, {theme}: the button's ink is the paint's, as its dot shows it, for each one pressed, and a pale blue for clear water",
                      got == want and len(set(got)) == len(got), json.dumps([got, want]))
                a, c2 = pg.evaluate("""() => { const d = [...document.querySelectorAll('#paintGroup [data-paint]')].map(e => e.getAttribute('data-paint')).filter(k => k !== 'water');
                  document.querySelector('#paintGroup [data-paint="' + d[0] + '"]').click(); document.querySelector('#paintSay [data-mix]').click(); document.querySelector('#paintGroup [data-paint="' + d[2] + '"]').click(); return [d[0], d[2]]; }""")
                mixed = pg.evaluate(INK)
                both = pg.evaluate("([a, c]) => SkriblWatercolor.hex([[a, .7], [c, .3]], 0.7)", [a, c2])
                pg.evaluate("() => { strokeOpacity = 1; }")
                pick(pg, "pen")
                back = pg.evaluate(INK)
                check(f"{label}, {theme}: ...two mixed show as their mix, and with the Pen it is the pen's own colour again",
                      mixed == both and pen == own and back == own, json.dumps([mixed, both, pen, own, back]))
                ctx.close()

    check("no page threw", not errs, "; ".join(errs[:3]))
    b.close()

bad = [n for ok, n in results if not ok]
print(f"\n{sum(1 for ok, _ in results if ok)}/{len(results)} passed" + ("  FAILURES: " + ", ".join(bad) if bad else ""))
sys.exit(1 if bad else 0)
