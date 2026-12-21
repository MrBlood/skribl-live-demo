"""THE CANVAS IS ALIVE: the drop and Let it dry (the owner's "All yes", Dec 16,
to the alive-canvas mock). lib/wetsign.js, one module for the Pad and Flip,
over lib/watercolor.js's moving() and busy().

  pad     The drop is the recording dot's sibling: gone while nothing is wet;
          full, its halo breathing, while the paint moves; an outline, still,
          while the paper is only damp; gone again once it is dry, each named
          for a screen reader, Let it dry lit while it shows and quiet when
          not. Painted where it sits, a 44px box to tap. Under Reduce Motion
          it holds still. Its blue reads against the header in both themes.
  drawer  A tap on the drop opens the drawer on Let it dry: the Brush tile
          open, Let it dry on screen, painted and focused, on a phone and a
          desk; under the Pen too, the paper's row alone (Watercolor's own
          settings stay its own), and once the drawer closes, back under
          Watercolor alone. The paper's row two by two, every label on one
          line.
  dry     Let it dry is a moment of the take's ({do: 'done'}), its own step of
          Undo, and the take goes on; it plays the drying as a time-lapse of
          about a second (not at once, never slower than the paint's own
          pace); the water it leaves is the water a fresh replay paints, a line
          laid during the time-lapse too; an Undo calls the time-lapse off.
  water   The Water slider says how long a line's paint keeps moving, as the
          engine measures it, for every Water (the owner's pick, Dec 17), in
          the drawer as it moves and in the page as it is served.
  tip     Once ever, the first time the drop shows at a lift: "Wet paint keeps
          moving until it dries.", under the drop; never over the take's tip,
          which says so first.
  replay  LET IT DRY IN EVERY REPLAY (W1, the owner's "All yes", Dec 19): every
          replay keeps up to a second of the pause after a Let it dry,
          whatever the pause rule, and Done's none (a new take): the Pad's
          clock and duration, Home's cards' (inlineplayer.js), the server's
          line (validation.py), the draw-back's join (drawback.py) and its
          preview (compose.js), all one rule. The paper dries over that
          pause, by the water's own level: partway at each point of it, the
          same however the replay got there, and ending on the very paper it
          ended on when it dried at once; a Done's still dries at once. In the
          Pad's own replay of a painting, at 1x, the drying is watched across
          the second, frame by frame.
  flip    The drop beside Play says how wet the page you are on is, and none
          while the Flip plays; a wet page's tile carries the drop as the page
          was left, still and named; a tap opens Flip's drawer on Let it dry
          (no tap away); Let it dry is a line of the page's own and dries it;
          the header still fits on a phone with the drop in it.

LETITDRY_ONLY=<part>[,<part>] runs those parts only (calibration).
"""
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from assertions import make_check  # noqa: E402

BASE = os.environ.get("SKRIBL_BASE", "http://127.0.0.1:5001")
results = []
check = make_check(results)
ONLY = {x.strip() for x in os.environ.get("LETITDRY_ONLY", "").split(",") if x.strip()}


def part(x):
    return not ONLY or x in ONLY


if ONLY:
    print(f"LETITDRY_ONLY={','.join(sorted(ONLY))}: part of the suite, not its run")

ERRS = []
DESK = dict(viewport={"width": 1280, "height": 860})
PHONE = dict(viewport={"width": 402, "height": 874}, device_scale_factor=2, is_mobile=True, has_touch=True)
TIP = "Wet paint keeps moving until it dries."
# The drop as it stands: shown, its state and name, painted where it sits, breathing, Let it dry.
DROP = """() => { const d = document.getElementById('wetDrop'), r = d.getBoundingClientRect(), b = document.getElementById('wcLetDry');
  const e = d.hidden ? null : document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
  const breath = d.getAnimations({ subtree: true }).filter(a => a.effect && a.effect.pseudoElement === '::before' && a.playState === 'running').length;
  const path = d.querySelector('path'), cs = getComputedStyle(path);
  return { shown: !d.hidden && r.width > 0, state: d.getAttribute('data-state') || '', name: d.getAttribute('aria-label'), painted: !!e && (e === d || d.contains(e)),
    w: Math.round(r.width), h: Math.round(r.height), breath, fill: cs.fill, halo: getComputedStyle(d, '::before').display,
    letDry: !b.disabled, quiet: getComputedStyle(b).opacity }; }"""
# The water's paint as it lies, in a number (the cells, not the clock).
PAINT = """(wc) => { const s = wc.snapshot(); let h = 2166136261 >>> 0;
  const eat = (a) => { const u = new Uint8Array(a.buffer, a.byteOffset, a.byteLength); for (let i = 0; i < u.length; i++) { h ^= u[i]; h = Math.imul(h, 16777619) >>> 0; } };
  ['H', 'S'].forEach(k => eat(s[k]));
  s.paints.forEach(p => { h ^= p.p; h = Math.imul(h, 16777619) >>> 0; eat(p.P); eat(p.D); eat(p.U); });
  return (h >>> 0).toString(16); }"""
# A fresh replay of the Pad's drawing, dried out at its end (the take's Done).
FRESH = """() => { const lg = getCanvasLogicalSize(); const tr = SkriblWatercolor.track(strokes, { w: Math.round(lg.width), h: Math.round(lg.height), paper: bgGrain || '', ground: bgColor });
  for (let g = 0; g < 1e5 && !tr.end(); g++); return tr.water; }"""


def watch(pg, tag):
    pg.on("pageerror", lambda e: ERRS.append(f"{tag} pageerror: {e}"))
    pg.on("console", lambda m: ERRS.append(f"{tag} console: {m.text[:200]}") if m.type == "error" else None)


def pad(b, size=PHONE, scheme="dark", motion="no-preference", water=5):
    ctx = b.new_context(**size, color_scheme=scheme, reduced_motion=motion)
    pg = ctx.new_page()
    watch(pg, "pad")
    pg.goto(BASE + "/skribl-pad")
    pg.wait_for_timeout(1500)
    pg.evaluate("() => { window.SkriblHints && SkriblHints.hide && SkriblHints.hide(); setCanvasGround('#f6f2ea'); }")
    pick(pg, "watercolor")
    pg.evaluate(f"() => {{ SkriblBrush.setWater('paint', 'cerulean'); SkriblBrush.setWater('w', {water}); }}")
    return ctx, pg


def pick(pg, brush):
    """Picked as a person picks it: the drawer, its Brush tile, the brush; the drawer put away."""
    pg.evaluate("() => { if (_padDrawerCtl.current() !== 'draw') openDrawer('draw'); }")
    pg.wait_for_timeout(450)
    if pg.evaluate("() => { const t = document.querySelector('.dp-tile[aria-expanded=true]'); return t ? t.dataset.dp : null; }") != "brush":
        pg.click(".dp-tile[data-dp=brush]")
        pg.wait_for_timeout(350)
    pg.click(f"[data-brush={brush}]")
    pg.wait_for_timeout(250)
    pg.evaluate("() => openDrawer(null)")
    pg.wait_for_timeout(450)


def line(pg, y, sel="#canvas", n=16):
    """A line across the drawing with a real mouse."""
    bx = pg.locator(sel).bounding_box()
    pg.mouse.move(bx["x"] + 0.2 * bx["width"], bx["y"] + y * bx["height"])
    pg.mouse.down()
    for i in range(1, n + 1):
        pg.mouse.move(bx["x"] + (0.2 + 0.6 * i / n) * bx["width"], bx["y"] + (y + 0.012 * (i % 3)) * bx["height"], steps=2)
        pg.wait_for_timeout(16)
    pg.mouse.up()
    pg.wait_for_timeout(60)


def until(pg, js, ms=15000):
    """Waits for js to hold; False if it never does (the row it is for then says so, red)."""
    try:
        pg.wait_for_function(js, timeout=ms)
        return True
    except Exception:
        return False


def letdry_seen(pg):
    return pg.evaluate("""() => { const b = document.getElementById('wcLetDry'), r = b.getBoundingClientRect(), e = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
      const t = document.querySelector('.dp-tile[aria-expanded=true]');
      return { painted: e === b || b.contains(e), focused: document.activeElement === b, tile: t ? t.dataset.dp : null,
        sliders: getComputedStyle(document.getElementById('wcW').closest('.dp-ink-row')).display !== 'none', paper: !document.getElementById('wcSets').hidden }; }""")


from playwright.sync_api import sync_playwright  # noqa: E402

with sync_playwright() as pw:
    b = pw.chromium.launch()

    # ------------------------------------------------------------------ pad
    if part("pad"):
        print("\nPAD — the drop")
        ctx, pg = pad(b, water=1)
        rest = pg.evaluate(DROP)
        # its room opening and closing: two frames after each change, is a glide under way? (no box read per frame)
        pg.evaluate("""() => { window.__glide = []; const d = document.getElementById('wetDrop');
          new MutationObserver(() => { const st = d.dataset.state; requestAnimationFrame(() => requestAnimationFrame(() => {
            window.__glide.push([st, d.getAnimations().filter(a => a.transitionProperty === 'width' && a.playState === 'running').length]); })); })
            .observe(d, { attributes: true, attributeFilter: ['data-state'] }); }""")
        line(pg, 0.42)
        pg.wait_for_timeout(120)
        mv = pg.evaluate(DROP)
        place = pg.evaluate("""() => { const d = document.getElementById('wetDrop'), dot = document.querySelector('#recIndicator .dot');
          return { sibling: d.parentElement.id === 'recIndicator' && dot.nextElementSibling === d,
            box: (() => { const a = getComputedStyle(d, '::after'); return [d.getBoundingClientRect().width - parseFloat(a.left) - parseFloat(a.right), d.getBoundingClientRect().height - parseFloat(a.top) - parseFloat(a.bottom)]; })() }; }""")
        until(pg, "() => document.getElementById('wetDrop').dataset.state === 'damp'")
        pg.wait_for_timeout(60)
        dp = pg.evaluate(DROP)
        until(pg, "() => document.getElementById('wetDrop').hidden")
        dry = pg.evaluate(DROP)
        check("the drop: gone while nothing is wet, Let it dry quiet (at 0.45)", not rest["shown"] and not rest["letDry"] and rest["quiet"] == "0.45", json.dumps(rest))
        check("...full and breathing while the paint moves (its halo, the ::before, animating), named 'The paint is still moving. Let it dry',"
              " painted where it sits, 16x18, Let it dry lit", mv["shown"] and mv["state"] == "moving" and mv["breath"] == 1 and mv["painted"]
              and mv["name"] == "The paint is still moving. Let it dry" and (mv["w"], mv["h"]) == (16, 18) and mv["letDry"] and mv["fill"] != "none", json.dumps(mv))
        check("...the recording dot's sibling in the take's readout, with a 44px box to tap", place["sibling"] and place["box"] == [44, 44], json.dumps(place))
        check("...an outline while the paper is only damp: no fill, no halo, no breath, named 'The paper is still damp. Let it dry', Let it dry lit",
              dp["shown"] and dp["state"] == "damp" and dp["fill"] == "none" and dp["halo"] == "none" and dp["breath"] == 0
              and dp["name"] == "The paper is still damp. Let it dry" and dp["letDry"], json.dumps(dp))
        check("...and gone once it is dry, Let it dry quiet again", not dry["shown"] and not dry["letDry"], json.dumps(dry))
        glide = pg.evaluate("() => window.__glide")
        check("...its room opens and closes as a glide, so nothing beside it hops: a width transition under way two frames after it"
              " shows and after it goes", ["moving", 1] in glide and glide[-1] == ["", 1], json.dumps(glide))
        ctx.close()
        # Reduce Motion: the drop holds still
        ctx, pg = pad(b, motion="reduce")
        line(pg, 0.42)
        pg.wait_for_timeout(150)
        st = pg.evaluate(DROP)
        check("under Reduce Motion the drop holds still: full while the paint moves, no breath", st["state"] == "moving" and st["breath"] == 0, json.dumps(st))
        ctx.close()
        # its blue against what is behind it, light and dark (a sign: 3:1)
        for scheme in ("light", "dark"):
            ctx, pg = pad(b, scheme=scheme)
            line(pg, 0.42)
            pg.wait_for_timeout(150)
            ink = pg.evaluate("""() => { const d = document.getElementById('wetDrop');
              const rgba = (s) => { const m = /rgba?\\(([^)]+)\\)/.exec(s || ''); if (!m) return null; const v = m[1].split(',').map(Number); return [v[0], v[1], v[2], v.length > 3 ? v[3] : 1]; };
              const lin = (c) => { c /= 255; return c <= 0.04045 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4); };
              const lum = (c) => 0.2126 * lin(c[0]) + 0.7152 * lin(c[1]) + 0.0722 * lin(c[2]);
              const over = (top, under) => [0, 1, 2].map(i => top[i] * top[3] + under[i] * (1 - top[3]));
              let g = [255, 255, 255]; const root = rgba(getComputedStyle(document.body).backgroundColor); if (root && root[3] >= 1) g = root.slice(0, 3);
              const stack = []; for (let e = d.parentElement; e; e = e.parentElement) { const c = rgba(getComputedStyle(e).backgroundColor); if (c && c[3] > 0) { stack.push(c); if (c[3] >= 1) break; } }
              for (let i = stack.length - 1; i >= 0; i--) g = over(stack[i], g);
              const c = rgba(getComputedStyle(d).color), a = lum(c), z = lum(g);
              return { ink: getComputedStyle(d).color, ratio: Math.round((Math.max(a, z) + 0.05) / (Math.min(a, z) + 0.05) * 100) / 100 }; }""")
            check(f"the drop's blue reads against the header behind it ({scheme}): 3:1 or more, as a sign must", ink["ratio"] >= 3, json.dumps(ink))
            ctx.close()

    # ------------------------------------------------------------------ drawer
    if part("drawer"):
        print("\nDRAWER — the tap, and the paper's row")
        for size, nm in ((PHONE, "phone"), (DESK, "desk")):
            ctx, pg = pad(b, size=size)
            line(pg, 0.42)
            pg.wait_for_timeout(100)
            (pg.tap if nm == "phone" else pg.click)("#wetDrop")
            pg.wait_for_timeout(1100)
            s = letdry_seen(pg)
            check(f"a tap on the drop opens the drawer on Let it dry ({nm}): the Brush tile open, Let it dry on screen, painted and focused",
                  s["tile"] == "brush" and s["painted"] and s["focused"], json.dumps(s))
            if nm == "phone":
                row = pg.evaluate("""() => [...document.querySelectorAll('#wcSets .dp-acts > button')].map(b => { const r = b.getBoundingClientRect(), k = b.querySelector('.dp-k');
                  return [k.textContent, Math.round(r.left), Math.round(r.top), Math.round(k.getBoundingClientRect().height)]; })""")
                xs, ys = sorted({r[1] for r in row}), sorted({r[2] for r in row})
                check("the paper's row two by two: Wet paper, Dry paper, then Let it dry, Wetness; every label on one line",
                      [r[0] for r in row] == ["Wet paper", "Dry paper", "Let it dry", "Wetness"] and len(xs) == 2 and len(ys) == 2
                      and all(r[3] <= 20 for r in row), json.dumps(row))
            # under the Pen: the paper's row alone, and back once the drawer closes
            pg.evaluate("() => openDrawer(null)")
            pg.wait_for_timeout(450)
            line(pg, 0.6)
            pick(pg, "pen")
            (pg.tap if nm == "phone" else pg.click)("#wetDrop")
            pg.wait_for_timeout(1100)
            p = letdry_seen(pg)
            pg.evaluate("() => openDrawer(null)")
            pg.wait_for_timeout(500)
            back = pg.evaluate("() => !document.getElementById('wcSets').hidden")
            check(f"...under the Pen too ({nm}): the paper's row alone, Watercolor's settings not shown; once the drawer closes, the row goes back under Watercolor alone",
                  p["painted"] and p["paper"] and not p["sliders"] and back is False, json.dumps({**p, "after": back}))
            ctx.close()

    # ------------------------------------------------------------------ dry
    if part("dry"):
        print("\nDRY — Let it dry")
        ctx, pg = pad(b, size=DESK)
        line(pg, 0.42)
        pg.wait_for_timeout(60)
        t = pg.evaluate("""() => new Promise(res => { const w = window._skriblPadWater(), u = undoStack.length, t0 = performance.now(); let mv = null, frames = 0;
          document.getElementById('wcLetDry').click();
          const q = strokes[strokes.length - 1];
          const f = () => { frames++; const now = performance.now() - t0; if (mv == null && !w.moving()) mv = now;
            if (!w.busy()) return res({ moving_ms: Math.round(mv), dry_ms: Math.round(now), frames, undo: undoStack.length - u, moment: q.wc && q.wc.do, recording, done: !document.getElementById('recordBtn').hidden });
            if (now > 12000) return res({ stuck: true }); requestAnimationFrame(f); };
          requestAnimationFrame(f); })""")
        check("Let it dry is a moment of the take's ({do: 'done'}) and its own step of Undo, and the take goes on (Done still there)",
              t.get("moment") == "done" and t.get("undo") == 1 and t.get("recording") is True and t.get("done") is True, json.dumps(t))
        check("...it plays the drying as a time-lapse of about a second: the paint moves for 0.7 to 1.6 s, never at once, and is dry by 3 s",
              t.get("moving_ms") is not None and 700 <= t["moving_ms"] <= 1600 and t["frames"] >= 30 and t["dry_ms"] <= 3000, json.dumps(t))
        # a line laid while the time-lapse plays; then Done: the water is a fresh replay's
        line(pg, 0.3)
        pg.wait_for_timeout(80)
        pg.evaluate("() => document.getElementById('wcLetDry').click()")
        pg.wait_for_timeout(250)
        line(pg, 0.6)
        pg.wait_for_timeout(300)
        pg.evaluate("() => document.getElementById('recordBtn').click()")
        until(pg, "() => !window._skriblPadWater().busy()")
        same = pg.evaluate(f"() => {{ const a = ({PAINT})(window._skriblPadWater()), z = ({PAINT})(({FRESH})()); return {{ live: a, fresh: z }}; }}")
        check("the water Let it dry leaves is the water a fresh replay paints, a line laid while its time-lapse played too",
              same["live"] == same["fresh"], json.dumps(same))
        ctx.close()
        # Undo calls the time-lapse off
        ctx, pg = pad(b, size=DESK, water=12)
        line(pg, 0.42)
        pg.wait_for_timeout(60)
        un = pg.evaluate("""() => new Promise(res => { document.getElementById('wcLetDry').click();
          setTimeout(() => { try { undoBtn.click(); } catch (e) { return res({ error: String(e) }); }
            setTimeout(() => { try { const w = window._skriblPadWater(); res({ lapse: !!PW.lapse, moving: w.moving(), busy: w.busy(), moment: strokes.some(q => q.wc && q.wc.do === 'done') }); }
              catch (e) { res({ error: String(e) }); } }, 600); }, 150); })""")
        check("an Undo calls the time-lapse off: its moment gone, the paint wet again and moving at its own pace, no time-lapse running",
              un == {"lapse": False, "moving": True, "busy": True, "moment": False}, json.dumps(un))
        ctx.close()

    # ------------------------------------------------------------------ water
    if part("water"):
        print("\nWATER — the slider says how long the paint moves")
        ctx, pg = pad(b, size=DESK)
        # Each Water's line on the engine, at four brush sizes: how long its paint moves, the middle of the four.
        said = pg.evaluate("""() => { const W = SkriblWatercolor, out = [];
          for (let w = 1; w <= 12; w++) { const t = [];
            for (const size of [5, 10, 20, 34]) {
              const wc = W.create(400, 600, { ground: '#f6f2ea' }), pts = [];
              for (let i = 0; i <= 30; i++) pts.push({ x: 60 + i * 9, y: 300 + (i % 3), size, t: i * 16 });
              const brush = { p: [['cerulean', 1]], w, b: 55, g: 65, e: 45 };
              for (let i = 0; i < pts.length; i++) { wc.to(pts[i].t); wc.line(pts, i, brush, pts[i].t, 0); }
              wc.lift(); let s = 0; while (wc.moving() && s < 3000) { wc.settle(0, 1); s++; } t.push(s / 30); }
            t.sort((a, z) => a - z); out.push([w, Math.round((t[1] + t[2]) / 2 * 100) / 100, SkriblBrush.waterSay(w)]); }
          return out; }""")
        wrong = []
        for w, moves, words in said:
            if w <= 3:
                if words != "a dry brush":
                    wrong.append([w, moves, words])
            else:
                got = words.replace("moves for about ", "").replace(" s", "")
                try:
                    ok_ = words.startswith("moves for about ") and abs(float(got) - moves) <= 0.1
                except ValueError:
                    ok_ = False
                if not ok_:
                    wrong.append([w, moves, words])
        check("the Water slider says how long a line's paint keeps moving, as the engine measures it (the middle of four brush sizes,"
              " to a tenth of a second), for every Water from 4 to 12, and 'a dry brush' at 3 or less", not wrong and len(said) == 12,
              json.dumps(wrong or said))
        # in the drawer as the slider moves, and in the page as it is served (no other words before the script runs)
        pg.evaluate("() => { if (_padDrawerCtl.current() !== 'draw') openDrawer('draw'); }")
        pg.wait_for_timeout(400)
        shown = pg.evaluate("""async () => { const r = document.getElementById('wcW'), v = document.getElementById('wcWVal'), seen = {};
          for (const w of [12, 4, 2, 5]) { r.value = String(w); r.dispatchEvent(new Event('input', { bubbles: true })); seen[w] = v.textContent; }
          const html = await (await fetch(location.pathname)).text(), m = /id="wcWVal">([^<]*)</.exec(html);
          return { seen, served: m ? m[1] : null }; }""")
        check("...the drawer says it as the slider moves (12, 4, 2 and back to 5), and the page is served saying the default's",
              shown["seen"] == {"12": "moves for about 4.8 s", "4": "moves for about 1.8 s", "2": "a dry brush", "5": "moves for about 2.2 s"}
              and shown["served"] == "moves for about 2.2 s", json.dumps(shown))
        ctx.close()

    # ------------------------------------------------------------------ tip
    if part("tip"):
        print("\nTIP — once ever")
        ctx = b.new_context(**PHONE)
        pg = ctx.new_page()
        watch(pg, "tip")
        pg.add_init_script("window.__skriblWetHintForce = true; window.__skriblTakeHintForce = true;")
        pg.goto(BASE + "/skribl-pad")
        pg.wait_for_timeout(1500)
        pg.evaluate("() => { window.SkriblHints && SkriblHints.hide && SkriblHints.hide(); try { localStorage.removeItem('skribl_hints_seen_v1'); } catch (e) {} setCanvasGround('#f6f2ea'); }")
        pick(pg, "watercolor")
        hint = "() => { const h = document.querySelector('.skribl-hint'); return h && !h.hidden && h.classList.contains('in') ? h.textContent.trim() : ''; }"
        line(pg, 0.42)
        pg.wait_for_timeout(400)
        first = pg.evaluate(hint)
        pg.evaluate("() => SkriblHints.hide()")
        pg.wait_for_timeout(300)
        line(pg, 0.6)
        pg.wait_for_timeout(400)
        second = pg.evaluate(hint)
        under = pg.evaluate("""() => { const h = document.querySelector('.skribl-hint'), d = document.getElementById('wetDrop'), a = h.getBoundingClientRect(), r = d.getBoundingClientRect();
          return { under: h.classList.contains('skribl-hint--under'), below: a.top >= r.bottom - 1 }; }""")
        pg.evaluate("() => SkriblHints.hide()")
        pg.wait_for_timeout(300)
        line(pg, 0.75)
        pg.wait_for_timeout(400)
        third = pg.evaluate(hint)
        check("the tip waits for the take's: at the first lift the take's tip shows, not this one", first.startswith("You") and TIP not in first, first)
        check("...then, at a lift with no tip up, 'Wet paint keeps moving until it dries.' hangs under the drop", second == TIP and under["under"] and under["below"],
              json.dumps({"text": second, **under}))
        check("...once ever: not again", third == "", third)
        ctx.close()

    # ---------------------------------------------------------------- replay
    if part("replay"):
        print("\nREPLAY — Let it dry in every replay (W1)")
        from skribl import validation as _val  # noqa: E402  (the repo is on the path, above)
        from social import drawback as _db  # noqa: E402
        CAPS = {"tight": 50, "trim": 250, "keep": None}
        WC = {"p": [["violet", 1]], "w": 12, "b": 50, "g": 50, "e": 40}
        INKC = "rgba(43, 37, 64, 1)"

        def letdry_drawing():
            """A painting's points: a wet line, Let it dry, ink 1.8 s on, Let it dry again with ink 0.3 s on,
            a wet line still running at its Done, and a new take (its clock again from nothing)."""
            pts, t = [], 0
            for i in range(14):
                q = {"x": 120 + i * 18, "y": 200 + (i % 3) * 4, "size": 34, "t": t, "color": "rgba(116, 82, 224, 0.55)"}
                if not i:
                    q.update(start=True, pen="water", wc=WC)
                pts.append(q); t += 40
            dry = lambda tt: {"x": 0, "y": 0, "size": 0.01, "t": tt, "color": "rgba(0, 0, 0, 0)", "start": True, "pen": "water", "wc": {"do": "done"}}
            pts.append(dry(t + 100)); t += 100 + 1800
            for i in range(6):
                q = {"x": 120 + i * 30, "y": 260, "size": 5, "t": t, "color": INKC}
                if not i:
                    q.update(start=True)
                pts.append(q); t += 40
            pts.append(dry(t)); t += 300
            for i in range(4):
                q = {"x": 140 + i * 30, "y": 300, "size": 5, "t": t, "color": INKC}
                if not i:
                    q.update(start=True)
                pts.append(q); t += 40
            for i in range(6):                              # paint still running at the Done, for it to dry
                q = {"x": 140 + i * 22, "y": 380, "size": 30, "t": t, "color": "rgba(116, 82, 224, 0.55)"}
                if not i:
                    q.update(start=True, pen="water", wc=WC)
                pts.append(q); t += 40
            pts.append(dry(t))                               # a Done: the take ends
            for i, tt in enumerate((20, 60, 100)):          # a new take, its clock from nothing
                q = {"x": 200 + i * 20, "y": 340, "size": 5, "t": tt, "color": INKC}
                if not i:
                    q.update(start=True)
                pts.append(q)
            return pts

        def want(pts, mode):
            """The rule, written once more here: each gap forward capped by the pause rule, the one after a
            Let it dry kept up to a second; a gap back in time (a new take) none."""
            cap, out, at = CAPS[mode], [0], 0
            for i in range(1, len(pts)):
                gap = pts[i]["t"] - pts[i - 1]["t"]
                if gap > 0:
                    a = pts[i - 1]
                    c = cap if (cap is None or not (a.get("start") and a.get("pen") == "water" and (a.get("wc") or {}).get("do") == "done")) else max(cap, 1000)
                    at += gap if c is None else min(gap, c)
                out.append(at)
            return out

        PTS = letdry_drawing()
        ctx = b.new_context(**PHONE)
        pg = ctx.new_page()
        watch(pg, "replay")
        pg.goto(BASE + "/skribl-pad")
        pg.wait_for_timeout(1200)
        pg.add_script_tag(url=BASE + "/static/skribl/inlineplayer.js")
        pg.wait_for_function("() => window.SkriblInline && SkriblInline.engine")
        CLOCKS = """([pts, mode]) => { const keep = strokes, km = pauseMode; strokes = pts; setPauseMode(mode);
          const pad = buildPlaybackTimeline().map(e => e.playT), dur = getPlaybackDuration(); strokes = keep; setPauseMode(km);
          return { pad, dur, cards: SkriblInline.engine.timeline(pts, mode).map(e => e.playT) }; }"""
        got, bad = {}, []
        for mode in ("tight", "trim", "keep"):
            js = pg.evaluate(CLOCKS, [PTS, mode])
            w = want(PTS, mode)
            server = _val._play_times({"strokes": PTS, "pauseMode": mode})[2]
            join = _db.played(PTS, mode)
            m1, m2, md = [i for i, q in enumerate(PTS) if (q.get("wc") or {}).get("do") == "done"]
            got[mode] = {"pause after the first Let it dry": w[m1 + 1] - w[m1], "after the second": w[m2 + 1] - w[m2], "after the Done": w[md + 1] - w[md]}
            for name, seq in (("the Pad", js["pad"]), ("Home's cards", js["cards"]), ("the server's line", server), ("the draw-back's join", join)):
                if [round(v) for v in seq] != w:
                    bad.append(f"{mode} {name}: {[round(v) for v in seq][13:18]} for {w[13:18]}")
            if round(js["dur"]) != w[-1]:
                bad.append(f"{mode} the Pad's duration {js['dur']} for {w[-1]}")
        check("every replay's clock keeps up to a second of the pause after a Let it dry, whatever the pause rule (Tight, Trim, "
              "Keep), and a Done's none (its next take starts its clock again): the Pad's timeline and duration, Home's cards' "
              "(inlineplayer.js), the server's line (validation.py) and the draw-back's join (drawback.py), point for point",
              not bad and got["tight"]["pause after the first Let it dry"] == 1000 and got["trim"]["pause after the first Let it dry"] == 1000
              and got["keep"]["pause after the first Let it dry"] == 1800 and got["tight"]["after the second"] == 300
              and got["tight"]["after the Done"] == 0, "; ".join(bad[:4]) or json.dumps(got))
        # The draw-back's preview (compose.js joined), its own code run here: the original's points timed as the join times them.
        src = Path(__file__).resolve().parents[1].joinpath("social", "static", "compose.js").read_text(encoding="utf-8")

        def lift(name):
            i = src.index("  function " + name + "(")
            j, depth = src.index("{", i), 0
            for k in range(j, len(src)):
                depth += {"{": 1, "}": -1}.get(src[k], 0)
                if depth == 0:
                    return src[i:k + 1]
        consts = src[src.index("  var OVERTURE = 3000"):src.index("  function letDry(")]
        prev_js = consts + lift("letDry") + "\n" + lift("joined")
        ANS = [{"x": 10, "y": 10, "size": 5, "t": 0, "color": INKC, "start": True}, {"x": 20, "y": 10, "size": 5, "t": 40, "color": INKC}]
        bad = []
        for mode in ("tight", "keep"):
            orig = {"frames": [{"strokes": PTS}], "pauseMode": mode, "canvasSize": {"w": 816, "h": 612}}
            mine = {"frames": [{"strokes": ANS}], "pauseMode": "tight"}
            prev = pg.evaluate("""([code, orig, mine]) => { const f = new Function('pagesOf', 'joinedPages', code + '; return joined;')(() => null, () => null);
              return f(orig, mine).frames[0].strokes.map(q => q.t); }""", [prev_js, orig, mine])
            post = [q["t"] for q in _db.join(orig, {"frames": [{"strokes": ANS}], "pauseMode": "tight"})["frames"][0]["strokes"]]
            if [abs(a - c) <= 1 for a, c in zip(prev[:len(PTS)], post[:len(PTS)])].count(False) or len(prev) != len(post):
                bad.append(f"{mode}: preview {prev[13:17]}, posted {post[13:17]}")
        check("...and the draw-back's preview (compose.js joined, its own code) times the original as the join posts it "
              "(within a millisecond's rounding), Let it dry's second and all", not bad, "; ".join(bad))

        # THE WATER: a real painting's water through the replay's own helper.
        ENGINE = """([pts]) => { const lg = getCanvasLogicalSize(), W = SkriblWatercolor;
          const opts = { w: Math.round(lg.width), h: Math.round(lg.height), paper: '', ground: '#f6f2ea' };
          const paint = (wc) => (%s)(wc), k = pts.findIndex(q => q.wc && q.wc.do === 'done'), done = pts.length - 4;
          const at = (fs) => { const T = W.track(pts, opts); for (let g = 0; g < 1e5 && !T.reach(k + 1); g++);
            const h0 = T.water.level(), lv = [];
            for (const f of fs) { for (let g = 0; g < 1e5 && !T.toward(k + 1, f); g++); lv.push([f, T.water.level(), T.water.busy()]); }
            return { T, h0, lv }; };
          const a = at([0.25, 0.5, 0.75]), b = at([0.5]), c = at([0.25, 0.5]);
          const seek = W.track(pts, opts); for (let g = 0; g < 1e5 && !seek.reach(pts.length); g++); seek.seek(3);
          for (let g = 0; g < 1e5 && !seek.reach(k + 1); g++); for (let g = 0; g < 1e5 && !seek.toward(k + 1, 0.5); g++);
          // across the pause, then on: against straight past it (dried at once, as before)
          for (let g = 0; g < 1e5 && !a.T.toward(k + 1, 1); g++); for (let g = 0; g < 1e5 && !a.T.reach(k + 2); g++);
          const S = W.track(pts, opts); for (let g = 0; g < 1e5 && !S.reach(k + 2); g++);
          // a Done: dry the moment the next take's first point is asked for
          const D = W.track(pts, opts); for (let g = 0; g < 1e5 && !D.reach(done + 1); g++);
          const busyAtDone = D.water.busy(); for (let g = 0; g < 1e5 && !D.reach(done + 2); g++);
          return { h0: a.h0, lv: a.lv, half: paint(b.T.water), twoSteps: paint(c.T.water), seek: paint(seek.water),
                   across: paint(a.T.water), straight: paint(S.water), doneDry: !D.water.busy(), busyAtDone }; }""" % PAINT
        e = pg.evaluate(ENGINE, [PTS])
        lv = [x[1] for x in e["lv"]]
        check("THE PAPER DRIES OVER THE PAUSE, by the water's own level: a quarter, half and three quarters of the way "
              "across it, the most water a cell holds is partway down from where it stood to the 0.02 that moves, lower "
              "each time, and still drying",
              e["h0"] > 0.1 and all(e["h0"] > v > 0.02 for v in lv) and lv[0] > lv[1] > lv[2] and all(x[2] for x in e["lv"]),
              json.dumps(e["lv"]) + f" from {e['h0']:.3f}")
        check("...the same however the replay got there: half way at once, by a quarter first, or seeking back and on, "
              "cell for cell", e["half"] == e["twoSteps"] == e["seek"], json.dumps({k: e[k] for k in ("half", "twoSteps", "seek")}))
        check("...and once across, the very paper it ended on when a replay dried it at once; a Done's (a take's end) "
              "still dries at once (dry the moment the replay reaches it)", e["across"] == e["straight"] and e["doneDry"] and not e["busyAtDone"],
              json.dumps({k: e[k] for k in ("across", "straight", "doneDry", "busyAtDone")}))
        ctx.close()

        # THE PAD'S OWN REPLAY, at 1x: a painting drawn with the mouse, Let it dry, ink after it, Done, Play.
        ctx, pg = pad(b, water=12)
        line(pg, 0.30, n=14)
        pg.wait_for_timeout(120)
        pg.evaluate("() => document.getElementById('wcLetDry').click()")
        pg.wait_for_timeout(1700)
        pick(pg, "pen")
        line(pg, 0.55, n=8)
        pg.wait_for_timeout(200)
        pg.evaluate("() => document.getElementById('recordBtn').click()")
        pg.wait_for_timeout(900)
        pg.evaluate("""() => { setPreviewSpeed(1); window.__w1 = []; const k = strokes.findIndex(q => q.wc && q.wc.do === 'done');
          const tick = () => { if (playing && playTimeline && playTimeline.water) { const w = playTimeline.water.water || playTimeline.water;
            window.__w1.push([performance.now(), (performance.now() - playStart) * replayRate, w.level(), w.busy(), w.moving()]); }
            if (!window.__w1done) requestAnimationFrame(tick); };
          window.__w1k = k; requestAnimationFrame(tick); document.getElementById('playBtn').click(); }""")
        pg.wait_for_function("() => playing", timeout=10000)
        pg.wait_for_function("() => !playing", timeout=60000)
        pg.evaluate("() => { window.__w1done = true; }")
        rp = pg.evaluate("""() => { const tl = buildPlaybackTimeline(), k = window.__w1k, e = tl.find(x => (x.i | 0) >= k), n = tl.find(x => (x.i | 0) >= k + 1);
          return { at: e ? e.playT : null, next: n ? n.playT : null, frames: window.__w1 }; }""")
        inpause = [f for f in rp["frames"] if rp["at"] is not None and rp["at"] <= f[1] <= rp["next"]]
        levels = [f[2] for f in inpause if f[3]]
        falls = [levels[i] - levels[i + 1] for i in range(len(levels) - 1)]
        total = (levels[0] - levels[-1]) if len(levels) > 1 else 0
        check("in the Pad's own replay of a painting at 1x, the pause after its Let it dry is a second, and the paint dries "
              "across it, watched frame by frame: ten frames or more with the paper drying, none taking half the fall",
              rp["next"] is not None and abs((rp["next"] - rp["at"]) - 1000) <= 1 and len(levels) >= 10 and total > 0
              and max(falls or [1]) <= total / 2,
              json.dumps({"pause": (rp["next"] - rp["at"]) if rp["next"] is not None else None, "frames drying": len(levels),
                          "fall": round(total, 3), "biggest": round(max(falls or [0]), 3)}))
        ctx.close()

    # ------------------------------------------------------------------ flip
    if part("flip"):
        print("\nFLIP — the drop beside Play, and on the tiles")
        # A 440 phone (the iPhone Pro Max): since the mode's box (Dec 19), wider than
        # the written "flip", the drop beside Play no longer fits a 402 with two pages
        # (the owner's pick: the box as picked, the drop on the tile there; the last
        # row below reads both).
        ctx = b.new_context(**dict(PHONE, viewport={"width": 440, "height": 956}))
        pg = ctx.new_page()
        watch(pg, "flip")
        pg.goto(BASE + "/flip")
        pg.wait_for_timeout(1500)
        pg.evaluate("() => { const t = document.querySelector('.skribl-hint'); if (t) t.click(); setBg('#f6f2ea'); }")
        pg.evaluate("() => { if (_flipDrawerCtl.current() !== 'draw') document.getElementById('penToolBtn').click(); }")
        pg.wait_for_timeout(500)
        pg.click(".dp-tile[data-dp=brush]")
        pg.wait_for_timeout(300)
        pg.click("[data-brush=watercolor]")
        pg.wait_for_timeout(300)
        pg.evaluate("() => _flipDrawerCtl.open(null)")
        pg.wait_for_timeout(500)
        FST = """() => { const d = document.getElementById('wetDrop'), r = d.getBoundingClientRect(), e = d.hidden ? null : document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
          const tiles = [...document.querySelectorAll('#strip > .frame')].map(t => { const m = t.querySelector('.tilemarks > .tilewet');
            return m ? [m.dataset.state, m.getAttribute('aria-label'), m.getAnimations({ subtree: true }).length] : null; });
          const hdr = document.querySelector('.header'); return { idx, drop: d.hidden ? '' : d.dataset.state, painted: !!e && (e === d || d.contains(e)), tiles, overflow: hdr.scrollWidth - hdr.clientWidth }; }"""
        line(pg, 0.35, sel="#pad", n=14)
        pg.wait_for_timeout(150)
        a = pg.evaluate(FST)
        pg.evaluate("() => addFrame(false)")
        pg.wait_for_timeout(600)
        z = pg.evaluate(FST)
        check("Flip: the drop beside Play says the page you are on is wet (painted where it sits), and its tile carries the drop, named",
              a["drop"] == "moving" and a["painted"] and a["tiles"] == [["moving", "Page 1: its paint is still wet", 0]], json.dumps(a))
        check("...on a dry page, none beside Play; the page left wet keeps its drop on its tile as it was left, still (it dries only while you are on it)",
              z["drop"] == "" and z["tiles"][0] == ["moving", "Page 1: its paint is still wet", 0] and z["tiles"][1] is None, json.dumps(z))
        pg.evaluate("() => buildStrip()")
        pg.wait_for_timeout(300)
        rb = pg.evaluate(FST)
        check("...and keeps it when the strip is made again", rb["tiles"][0] == ["moving", "Page 1: its paint is still wet", 0], json.dumps(rb))
        pg.evaluate("() => { idx = 0; buildStrip(); render(); }")
        pg.wait_for_timeout(300)
        pg.tap("#wetDrop")
        pg.wait_for_timeout(1100)
        s = pg.evaluate("() => { const b = document.getElementById('wcLetDry'), r = b.getBoundingClientRect(), e = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); return { drawer: _flipDrawerCtl.current(), painted: e === b || b.contains(e) }; }")
        check("...a tap on it opens Flip's drawer on Let it dry (the drop is no tap away)", s == {"drawer": "draw", "painted": True}, json.dumps(s))
        g0 = pg.evaluate("() => frame().strokeGroups.length")
        pg.click("#wcLetDry")
        until(pg, "() => !_flipWater.busy()")
        pg.evaluate("() => _flipDrawerCtl.open(null)")
        pg.wait_for_timeout(500)
        d = pg.evaluate(f"() => ({{ ...({FST})(), groups: frame().strokeGroups.length - {g0}, last: frame().strokes[frame().strokes.length - 1].wc }})")
        check("...Let it dry is a line of the page's own (one group, one step of Undo) and dries it: no drop beside Play or on its tile",
              d["groups"] == 1 and d["last"] == {"do": "done"} and d["drop"] == "" and d["tiles"][0] is None, json.dumps(d))
        # while the Flip plays, none
        line(pg, 0.6, sel="#pad", n=14)
        pg.wait_for_timeout(100)
        pg.evaluate("() => document.getElementById('play').click()")
        pg.wait_for_timeout(700)
        p = pg.evaluate(FST)
        pg.evaluate("() => { if (playing) document.getElementById('play').click(); }")
        check("...while the Flip plays, no drop beside Play", p["drop"] == "", json.dumps(p))
        ctx.close()
        # the header still fits on a phone with the drop in it
        fits = {}
        for w in (360, 375, 402, 440):
            ctx = b.new_context(viewport={"width": w, "height": 800}, device_scale_factor=2, is_mobile=True, has_touch=True)
            pg = ctx.new_page()
            watch(pg, "flip-fit")
            pg.goto(BASE + "/flip")
            pg.wait_for_timeout(1300)
            pg.evaluate("() => { const t = document.querySelector('.skribl-hint'); if (t) t.click(); SkriblBrush.setBrush('watercolor'); addFrame(false); }")
            pg.wait_for_timeout(400)
            line(pg, 0.4, sel="#pad", n=10)
            pg.wait_for_timeout(100)
            fits[w] = pg.evaluate("""() => { const d = document.getElementById('wetDrop'), r = d.getBoundingClientRect(), e = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
              // the wordmark and every control, left to right: each on the screen, none over the one before
              const boxes = ['.flip-word', '#play', '#wetDrop', '#postBtn', '#tuneBtn', '#moreBtn'].map(s => document.querySelector(s))
                .filter(x => x && x.offsetParent && x.getBoundingClientRect().width).map(x => { const q = x.getBoundingClientRect(); return [Math.round(q.left), Math.round(q.right)]; })
                .sort((a, z) => a[0] - z[0]);
              const on = boxes.every(q => q[0] >= 0 && q[1] <= innerWidth), apart = boxes.every((q, i) => !i || q[0] >= boxes[i - 1][1]);
              const m = document.querySelector('#strip > .frame.on .tilewet');
              const t = document.querySelector('.flip-word .brand-tag--box'), box = !!t && getComputedStyle(t).display !== 'none' && t.getClientRects().length > 0;
              return { on, apart, box, painted: !d.hidden && (e === d || d.contains(e)), letDry: !document.getElementById('wcLetDry').disabled, tile: m ? m.dataset.state : '', boxes }; }""")
            ctx.close()
        check("Flip's header keeps its room on a phone: the wordmark and every control on the screen and none over another (360, 375, 402,"
              " 440), the mode's box put away at 360, where Play would run into it, as the Pad sheds its mode first; the drop beside Play"
              " where it fits (440), and where it does not (360, 375, and 402 since the mode's box, the owner's pick of Dec 19) the page's"
              " tile carries it, Let it dry lit all the same",
              all(v["on"] and v["apart"] and v["letDry"] and v["tile"] == "moving" for v in fits.values()) and fits[440]["painted"]
              and not fits[360]["painted"] and not fits[375]["painted"] and not fits[402]["painted"]
              and not fits[360]["box"] and fits[375]["box"] and fits[402]["box"] and fits[440]["box"], json.dumps(fits))

    check("no page errors and no console errors, in every page the suite opened", not ERRS, f"{len(ERRS)}: {ERRS[:4]}")
    b.close()

bad = [r for r in results if not r[0]]
print(f"\n{'=' * 62}\n{len(results) - len(bad)}/{len(results)} passed" + (f"  FAILURES: {', '.join(r[1] for r in bad)}" if bad else ""))
sys.exit(1 if bad else 0)
