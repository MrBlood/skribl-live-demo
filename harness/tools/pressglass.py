#!/usr/bin/env python3
"""Press every button of the Pad or of Flip, and read the glass: a press that changes nothing on it told nobody anything.

THE OWNER, Dec 25: "If you click a button it should tell you its outcome unless
it's a link." The site's own buttons are pressed by harness/verify_outcomes.py,
which knows what the site says and where. An editor answers in a hundred ways
(a drawer, a swatch, ink), so here nothing is listed: a picture of the screen
before the press and pictures for a second and a half after it, in the owner's
phone's own frame (ownphone.py), and if they are all the same the press was a
silence. The buttons are found by pressing: what one reveals is pressed too,
two doors deep, three through the menu; one of each kind.

Its first walk (Dec 25, 201 presses) found one silent button in each editor,
the same one, which every suite of that sheet had pressed: they asked the
clipboard. Not a suite: run it when a control is added or a sheet changes.

    harness/bootstrap.sh /tmp/skribl-venv 5701        a server; open the Pad once first, or the first page is slow
    python3 harness/tools/pressglass.py Pad OUT.json 0 3      a third of the Pad: doors 0, 3, 6...
        BASE=http://127.0.0.1:5701  LIMIT=300 (seconds; what is left is said)

Three thirds side by side take about three minutes. Prints each silence, each
error of the page's own and each button it could not reach; OUT.json has every
press, what changed (a box) and whether only the button itself did.
NOT PRESSED: anything that needs a photo, a song or a second page on the
drawing first; a link; a slider; the canvas.
"""
import io
import json
import os
import re
import sys
import time
from pathlib import Path

from PIL import Image, ImageChops
sys.path.insert(0, str(Path(__file__).resolve().parent))
import ownphone  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

if len(sys.argv) < 5 or sys.argv[1] not in ("Pad", "Flip"):
    sys.exit(__doc__)
ED, OUT, SLICE, OF = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
BASE = os.environ.get("BASE", "http://127.0.0.1:5701")
E = {"Pad": ("/skribl-pad", "#canvas", "pad"), "Flip": ("/flip", "#pad", "flip")}[ED]
T0, LIMIT = time.time(), float(os.environ.get("LIMIT", "300"))
MARK = """() => { let n = 0; const out = [];
  document.querySelectorAll('button, [role=button]:not(a), [role=switch], [role=radio], summary').forEach(b => {
    b.removeAttribute('data-press');
    if (!b.checkVisibility({ opacityProperty: true, visibilityProperty: true }) || b.disabled || b.getAttribute('aria-disabled') === 'true' || b.closest('[hidden], [inert]')) return;
    const r = b.getBoundingClientRect(); if (r.width < 6 || r.height < 6) return;
    b.setAttribute('data-press', ++n);
    const label = (b.getAttribute('aria-label') || b.textContent || b.title || '').replace(/\\s+/g, ' ').trim().slice(0, 50);
    const kind = b.id ? '#' + b.id : String(b.className).split(' ').filter(c => !/^(is-|active|on$|sel|open)/.test(c)).slice(0, 2).join('.') + ' ' + [...b.attributes].filter(a => a.name.startsWith('data-') && !/^data-(press|tip|lc-)/.test(a.name)).map(a => a.name).join(' ');
    out.push([n, label, kind, b.getAttribute('aria-pressed') === 'true' || b.getAttribute('aria-checked') === 'true' || b.getAttribute('aria-selected') === 'true' || b.classList.contains('active')]); });
  return out; }"""


def shot(pg):
    return Image.open(io.BytesIO(pg.screenshot(animations="disabled", caret="hide"))).convert("RGB")


def rest(pg, ms=1600):
    """The screen once two pictures of it in a row are the same."""
    was, t = shot(pg), time.time()
    while time.time() - t < ms / 1000:
        pg.wait_for_timeout(140)
        now = shot(pg)
        if not ImageChops.difference(was, now).getbbox():
            return now
        was = now
    return was


with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(color_scheme="light", reduced_motion="reduce", permissions=["clipboard-read", "clipboard-write"], accept_downloads=True, **dict(ownphone.SCREEN, device_scale_factor=1))
    ownphone.dress(ctx)
    pg = ctx.new_page()
    pg.set_default_timeout(3500)
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)[:140]))
    downs = []
    pg.on("download", lambda d: downs.append(d.suggested_filename))
    pg.on("filechooser", lambda f: downs.append("a file picker"))
    ownphone.frame(pg)

    def boot():
        pg.goto(BASE + E[0], wait_until="load", timeout=20000)
        pg.wait_for_function(f"() => window.__skriblBoot && window.__skriblBoot.{E[2]}", timeout=15000)
        pg.evaluate("() => { if (window.SkriblHints) SkriblHints.hide(); document.querySelectorAll('.lc-card').forEach(c => c.remove()); const o = document.querySelector('.othertab'); if (o) o.hidden = true; }")

    boot()
    bx = pg.locator(E[1]).bounding_box()
    for dy in (-60, 0, 60):      # three lines, kept: every state after begins from the draft
        pg.mouse.move(bx["x"] + 90, bx["y"] + bx["height"] / 2 + dy)
        pg.mouse.down()
        for k in range(12):
            pg.mouse.move(bx["x"] + 90 + k * 14, bx["y"] + bx["height"] / 2 + dy + (k % 5) * 4)
        pg.mouse.up()
        pg.wait_for_timeout(150)
    if ED == "Pad":
        pg.click("#recordBtn")
    pg.wait_for_timeout(1700)
    keep = pg.evaluate("() => JSON.stringify(Object.fromEntries(Object.entries(localStorage).filter(([k]) => !/:(waiting|holds|owner|done)/.test(k))))")

    def state(path):
        pg.evaluate("(k) => { window.addEventListener('pagehide', e => e.stopImmediatePropagation(), true); localStorage.clear(); const d = JSON.parse(k); Object.keys(d).forEach(x => localStorage.setItem(x, d[x])); }", keep)
        boot()
        pg.wait_for_timeout(350)
        for kind, label in path:
            rows = pg.evaluate(MARK)
            n = next((r[0] for r in rows if r[2] == kind and r[1] == label), None) or next((r[0] for r in rows if r[2] == kind), None)
            if n is None:
                return None
            pg.locator(f'[data-press="{n}"]').tap()
            pg.wait_for_timeout(420)
        return pg.evaluate(MARK)

    seen, res, base = set(), [], state([])
    todo = [[]]
    first = True
    while todo and time.time() - T0 < LIMIT:
        path = todo.pop(0)
        rows = state(path) if path else base
        if rows is None:
            continue
        old = {r[2] for r in base} if path else set()
        for i, (n, label, kind, on) in enumerate(rows):
            if time.time() - T0 > LIMIT:
                break
            if not path and i % OF != SLICE:
                continue
            if kind in seen or (path and kind in old):
                continue
            seen.add(kind)
            now = state(path)
            if now is None:
                break
            m = next((r[0] for r in now if r[2] == kind and r[1] == label), None) or next((r[0] for r in now if r[2] == kind), None)
            if m is None:
                continue
            t = pg.locator(f'[data-press="{m}"]')
            try:
                t.tap(trial=True, timeout=900)
            except Exception:
                continue
            was, d0, u0, e0 = rest(pg), len(downs), pg.url, len(errs)
            box = t.bounding_box()
            try:
                t.tap()
            except Exception as e:
                res.append({"path": [x[1] or x[0] for x in path], "button": label, "kind": kind, "error": str(e).splitlines()[0][:100]})
                continue
            changed, t1 = None, time.time()
            while time.time() - t1 < 1.5:
                pg.wait_for_timeout(180)
                try:
                    changed = ImageChops.difference(was, shot(pg)).getbbox()
                except Exception:
                    changed = (0, 0, 402, 812)
                if changed and time.time() - t1 > 0.5:
                    break
            only = bool(changed and box and changed[0] >= box["x"] - 6 and changed[1] >= box["y"] - 6 and changed[2] <= box["x"] + box["width"] + 6 and changed[3] <= box["y"] + box["height"] + 6)
            r = {"path": [x[1] or x[0] for x in path], "button": label, "kind": kind, "chosen": on, "changed": changed, "itself only": only}
            if len(downs) > d0: r["file"] = downs[-1]
            if pg.url != u0: r["went"] = pg.url
            if len(errs) > e0: r["errors"] = errs[e0:]
            res.append(r)
            if changed and not only and len(path) < (3 if path and re.search("menu|more", path[0][0], re.I) else 2) and "went" not in r:
                try:
                    more = [x for x in pg.evaluate(MARK) if x[2] not in {y[2] for y in now}]
                except Exception:
                    more = []
                if more:
                    todo.append(path + [(kind, label)])
    b.close()
Path(OUT).write_text(json.dumps(res, indent=1))
for r in res:
    silent = not r.get("changed") and not r.get("file") and not r.get("went") and not r.get("chosen")
    if silent or r.get("error") or r.get("errors"):
        print(("** SILENT  " if silent and not r.get("error") else "   ") + " > ".join(r["path"] + [r["button"] or r["kind"]]), "|", r["kind"], "|", {k: r[k] for k in ("changed", "chosen", "error", "errors") if r.get(k)})
print(f"{ED} {SLICE}/{OF}: {len(res)} pressed in {time.time() - T0:.0f} s, {len(todo)} doors left")
