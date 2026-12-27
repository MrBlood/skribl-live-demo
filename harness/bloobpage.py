"""A Bloob on a page of its own, for a check to type into (lib/bloob.js), and what holds its field to its ink.

Used by verify_bloob.py, and by webkit_smoke.py in the iPhone's engine after a merge. Not a suite.
`mount(pg, base, ...)` puts it on a page; `apart(pg)` reads each letter of the field, drawn as a box
(window.SKRIBL_BLOOB_BOXES), off the paint and against where the ink puts it.
"""
import io
import os

import waits

S = "/static/skribl/"
PAGE = """<!doctype html><html lang="en"><head><meta charset="utf-8"><title>A Bloob</title><meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="stylesheet" href="%(s)sbloob.css"><style>html,body{margin:0;height:100%%;overflow:hidden;background:#fff}#room{position:fixed;inset:0;overflow:hidden}
#bar{position:absolute;left:0;right:0;top:0;height:72px;background:#eee}#stage{position:absolute;left:12px;right:12px;top:262px}#paper{position:relative;aspect-ratio:4/3;border-radius:24px;background:#f6f2ea;overflow:hidden}
#dock{position:absolute;left:0;right:0;bottom:34px;height:56px;background:#ddd}.tall #stage{left:24px;right:24px;top:92px}.tall #paper{aspect-ratio:9/16}</style></head><body%(cls)s>
<div id="room"><div id="bar" class="bl-moves"></div><div id="stage" class="bl-moves"><div id="paper"></div></div><div id="dock" class="bl-moves"></div></div>
<div id="txSheet" hidden data-print="%(s)sfonts/text-print.json" data-script="%(s)sfonts/text-script.json" data-skribl="%(s)sfonts/text-skribl.json" data-blooby="%(s)sfonts/text-blooby.json"></div>
<script src="%(s)slib/textwrite.js"></script><script src="%(s)slib/bloob.js"></script></body></html>"""
MOUNT = """(o) => { window.skriblLoadVendor = () => new Promise((ok, no) => { if (window.SkriblTextLook) return ok(); const s = document.createElement('script'); s.src = '%slib/textlook.js'; s.onload = ok; s.onerror = no; document.head.append(s); });
  const f = HTMLElement.prototype.focus; window.ASKED = []; HTMLElement.prototype.focus = function (q) { ASKED.push(q && q.preventScroll === true); return f.apply(this, arguments); };
  window.SAID = []; window.B = SkriblBloob.mount(document.getElementById('paper'), { size: () => o.tall ? { width: 531, height: 944 } : { width: 816, height: 612 }, paper: () => o.paper || '#f6f2ea', changed: (w) => SAID.push(w), played: (on) => SAID.push(on ? 'plays' : 'rests') });
  B.fit(); return B.put(o.bloob || null).then(() => true); }""" % S
TELL = """() => { const n = B.now(), f = B.field; return { text: f.value, a: f.selectionStart, b: f.selectionEnd, on: document.activeElement === f, cap: n.cap, k: n.k, tall: n.tall, bare: n.bare, inner: n.inner, caret: n.caret,
  rows: n.rows, scroll: B.view.scrollTop, room: B.view.clientHeight, sh: f.scrollHeight, ch: f.clientHeight, look: B.look(), can: B.can() }; }"""
BOXES = ".bl-ink,.bl-caret,.bl-quiet{display:none!important}.bl-field{color:#e00!important;-webkit-text-fill-color:#e00!important}"


def mount(pg, base, tall=False, boxes=False, bloob=None, before=None, paper=None):
    """A Bloob on `pg`, holding `bloob`, its lines laid out."""
    pg.route("**/a-bloob", lambda r: r.fulfill(body=PAGE % {"s": S, "cls": ' class="tall"' if tall else ""}, content_type="text/html"))
    if boxes:
        pg.add_init_script("window.SKRIBL_BLOOB_BOXES = true")
    if before:
        pg.add_init_script(before)
    pg.goto(base + "/a-bloob")
    pg.evaluate(MOUNT, {"tall": tall, "bloob": bloob, "paper": paper})
    waits.until(pg, "() => B.now().rows.length > 0", "the Bloob's lines")
    if boxes:
        pg.add_style_tag(content=BOXES)
    return pg


def apart(pg):
    """Each letter's box, as painted, against where the ink puts it: the worst edge, in screen px of the page, and what was not there."""
    from PIL import Image
    said, dsf = pg.evaluate(TELL), pg.evaluate("() => devicePixelRatio")
    view = pg.evaluate("() => { const r = B.view.getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }")
    im = Image.open(io.BytesIO(pg.screenshot(clip={"x": view[0], "y": view[1], "width": view[2], "height": view[3]}))).convert("RGB")
    px, k, cap = im.load(), said["k"], said["cap"]
    worst, missing, seen = 0.0, [], 0
    for r in said["rows"]:
        y = int(((r["y"] - 0.35 * cap) * k - said["scroll"]) * dsf)
        if not 0 <= y < im.height:
            continue
        runs, start = [], None
        for x in range(im.width + 1):
            red = x < im.width and px[x, y][0] > 200 and px[x, y][1] < 110
            if red and start is None:
                start = x
            elif not red and start is not None:
                runs.append((start / dsf, x / dsf))
                start = None
        line = said["text"][r["a"]:r["b"]]
        want = [((r["x"] + (r["at"][i] * 0.75 + r["at"][i + 1] * 0.25) * cap) * k, (r["x"] + (r["at"][i] * 0.25 + r["at"][i + 1] * 0.75) * cap) * k) for i, ch in enumerate(line) if ch not in " \t"]
        if len(runs) != len(want):
            missing.append((line[:30], len(runs), len(want)))
            continue
        seen += len(want)
        worst = max([worst] + [max(abs(a - c), abs(b_ - d)) for (a, b_), (c, d) in zip(runs, want)])
        if os.environ.get("BLOOB_SAY"):
            print("     ", line[:24], [round(a - c, 2) for (a, _), (c, _d) in zip(runs, want)][::6])
    return round(worst, 2), missing, seen, said
