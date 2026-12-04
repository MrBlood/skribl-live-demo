#!/usr/bin/env python3
"""Wrap, step 3: the paper comes off (DECISIONS.md, "Wrap, mocked", 5, 7, 8).

THE OWNER, Dec 2, one question at a time, mocked on the real Post sheet and
link page: how the paper comes off is the artist's pick of four, Lift,
Slide, Peel and Unwrap, Peel until they pick ("peel does not look like it's
peeling, unwrap either", then "unwrap should peel the 4 parts back"); the
drawing begins as the paper comes off, a third of the way in; Reduce Motion
is a fade. "do we have to have a play on it?": no, the paper is the button,
a small Open tag in its corner (a bow and the word, crisp, an edge, no
shadow), and a tap anywhere on it opens it. Once open, it stays open
("make sure it doesn't restart with wrapping paper anymore"). It is wrapped
every visit: nothing remembers who opened what.

WHAT IS ASKED, AND HOW IT IS READ
  * THE SHEET: "Comes off", the one pill (Lift, Slide, Peel, Unwrap), only
    with Wrapping paper, Peel chosen at first, every word whole on a phone;
    Lift chosen and posted, the drawing carries `wrap.paper.off`; Peel left
    as it is carries none (the post it always was). Flip's sheet the same.
    A draft keeps how it comes off; Wrap it again opens on it.
  * THE SERVER: a way that is not one of the four (or a list for one) is
    refused, a 400 and never a 500.
  * THE PAPER IS THE BUTTON, AT REST: the button is the paper's box; at the
    drawing's middle what is painted is the button (a tap anywhere opens),
    nothing else over the paper; the tag is painted inside the paper's
    corner, says Open, is its accessible name, 14px 600, its ink 4.5:1 and
    up on its own ground, its edge showing (1.25:1), no shadow; the same
    tag in dark (it belongs to the paper, not the page) and on a desk.
  * IT COMES OFF THE ARTIST'S WAY, READ ON EVERY FRAME after a tap away
    from the tag, for each of the four: the paper is on the page about the
    way's own time (Lift 0.8 s, Slide 0.9, Peel 1.5, Unwrap 2.2), it glides
    (many frames part-way, no step bigger than the way's own pace allows),
    and the drawing begins a third of the way in (0.35 of the time). While
    the paper is there the nib is under it, by the order of what is painted
    at the nib, and once it has gone the nib is back on top.
  * ONCE OPEN, IT STAYS OPEN: Watch again and a scrub play the drawing
    alone, at once, no paper and no wait.
  * WRAPPED EVERY VISIT: the page loaded again is wrapped again.
  * A SCRUB BEFORE OPENING: the paper goes in a moment and nothing waits.
  * REDUCE MOTION: Unwrap is a fade, every part of the paper still there,
    fainter, until it has gone, in about 0.4 s; the drawing waits a third.
  * THE KEYBOARD: Tab reaches the paper, its ring painted; Enter opens it
    and the keyboard goes on to Play, which now says Pause.
  * FLIP: posted in Unwrap from Flip's sheet; its link page opens the same.

WRAPOPEN_PART=sheet,server,rest,ways,again,scrub,reduce,keys,flip runs
some parts (a calibration's trimmed run).
"""
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

from assertions import make_check

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "harness"))
BASE = os.environ.get("SKRIBL_BASE", "http://127.0.0.1:5001")
results = []
check = make_check(results, with_detail=True)
PART = [p for p in (os.environ.get("WRAPOPEN_PART") or "").split(",") if p]


def part(name):
    return not PART or name in PART


try:
    from playwright.sync_api import sync_playwright
except ImportError as exc:
    print(f"SUITE-SKIPPED: {exc}")
    print("No assertions were executed. This is NOT evidence the paper comes off.")
    raise SystemExit(77)
import browsing  # noqa: E402

PHONE = dict(viewport={"width": 402, "height": 874}, device_scale_factor=2, is_mobile=True, has_touch=True)
DESK = dict(viewport={"width": 1280, "height": 800})
DEMOS = ROOT / "skribl" / "static" / "help" / "demos"
CAT = json.loads((DEMOS / "cat.json").read_text())
WAVE = DEMOS / "flip-wave.json"
# lib/wrapopen.js's own times (ms), and the lead: the drawing begins 0.35 in.
MS = {"lift": 800, "slide": 900, "peel": 1500, "unwrap": 2200}
FADE, QUICK, LEAD = 400, 180, 0.35
# HOW FAST THE PAPER MAY LEAVE, as a share of the way's own time: the most of
# it that goes in one frame, per ms, times the way's ms. Measured on this box:
# Lift 3.3, Slide 3.2, Peel 4.6, Unwrap 6.4 (its four folds peel together, so
# it leaves fastest; Flip's the same). A step, a third of the paper gone in
# one frame, is 15 and up; a frozen moment and then a jump is a step too.
PACE = 10

SHEET = """() => { const row = document.getElementById('postWrapOff'), bs = [...row.querySelectorAll('button')];
  const r = row.getBoundingClientRect();
  return { shown: !!(row.offsetParent) && r.height > 0,
    label: document.getElementById('postWrapOffLabel').textContent.trim(),
    words: bs.map(b => b.textContent.trim()), on: bs.filter(b => b.classList.contains('on')).map(b => b.dataset.off),
    pressed: bs.filter(b => b.getAttribute('aria-pressed') === 'true').map(b => b.dataset.off),
    whole: bs.every(b => b.scrollWidth <= b.clientWidth + 0.5),
    state: window.SkriblWrapPaper ? SkriblWrapPaper.state().off : null }; }"""

# What is painted at rest: the button, the tag and what they wear.
REST = """() => { const w = document.querySelector('.canvas-wrap'), btn = w && w.querySelector('.wrap-open');
  if (!btn) return null;
  const tag = btn.querySelector('.wrap-open-tag'), c = document.getElementById('canvas'), img = w.querySelector('.wrap-paper');
  const b = btn.getBoundingClientRect(), t = tag.getBoundingClientRect(), r = c.getBoundingClientRect();
  const mid = document.elementFromPoint(r.left + r.width * 0.6, r.top + r.height * 0.4);
  const tg = document.elementFromPoint(t.left + t.width / 2, t.top + t.height / 2);
  const cs = getComputedStyle(tag);
  return { box: [b.left - r.left, b.top - r.top, b.width - r.width, b.height - r.height].map(v => Math.round(v * 10) / 10),
    paper: !!img, mid: mid === btn || btn.contains(mid), tag: !!tg && (tg === tag || tag.contains(tg)),
    inside: t.left >= r.left + 6 && t.bottom <= r.bottom - 6 && t.right <= r.right - 6 && t.top >= r.top + 6,
    words: tag.textContent.trim(), name: (btn.getAttribute('aria-label') || btn.textContent).trim(),
    shadow: cs.boxShadow, border: [cs.borderTopWidth, cs.borderTopStyle, cs.borderTopColor],
    bg: cs.backgroundColor, ink: cs.color, size: cs.fontSize, weight: cs.fontWeight }; }"""

# Read on every frame from a tap (or Enter) until `ms` after it: the paper's
# canvas and how much of it is painted, the button, the nib, the bar; now and
# then the order of what is painted at the nib (pointer-events let through
# for the one reading, as the paper and the nib take no taps).
WATCH = """(ms) => { const w = document.querySelector('.canvas-wrap'), nib = w.querySelector('.player-nib'),
    fill = document.getElementById('playerProgressFill');
  const tiny = document.createElement('canvas'); tiny.width = 48; tiny.height = 36;
  const tx = tiny.getContext('2d', { willReadFrequently: true });
  const o = window.__open = { log: [], done: false, t0: null, z0: getComputedStyle(nib).zIndex, z1: null };
  let lastZ = -1e9;
  addEventListener('click', () => { if (o.t0 === null) o.t0 = performance.now(); }, true);
  const read = (now) => {
    if (o.t0 !== null) {
      const off = w.querySelector('.wrap-off'), row = { t: Math.round(now - o.t0), off: !!off, btn: !!w.querySelector('.wrap-open'),
        img: !!w.querySelector('.wrap-paper'), nib: !nib.hidden, fill: parseFloat(fill.style.width) || 0,
        page: window.__skriblPlayerPage ? window.__skriblPlayerPage() : null };
      if (off) {
        tx.clearRect(0, 0, 48, 36); tx.drawImage(off, 0, 0, 48, 36);
        const d = tx.getImageData(0, 0, 48, 36).data; let a = 0, n = 0;
        for (let i = 3; i < d.length; i += 4) { a += d[i]; if (d[i] > 6) n++; }
        row.cov = a / (255 * 48 * 36); row.reach = n / (48 * 36);
        if (!nib.hidden && now - lastZ > 80) {
          lastZ = now;
          const r = nib.getBoundingClientRect(), pe = [off.style.pointerEvents, nib.style.pointerEvents];
          off.style.pointerEvents = nib.style.pointerEvents = 'auto';
          const hit = document.elementsFromPoint(r.left + r.width / 2, r.top + r.height / 2);
          off.style.pointerEvents = pe[0]; nib.style.pointerEvents = pe[1];
          row.under = hit.indexOf(off) >= 0 && hit.indexOf(nib) > hit.indexOf(off);
        }
      }
      o.log.push(row);
      if (now - o.t0 > ms) { o.done = true; o.z1 = getComputedStyle(nib).zIndex; return; }
    }
    requestAnimationFrame(read);
  };
  requestAnimationFrame(read); }"""


def http(method, url, body=None):
    h = {"Content-Type": "application/json"} if body is not None else {}
    req = urllib.request.Request(url, data=json.dumps(body).encode() if body is not None else None, method=method, headers=h)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()


def payload_of(public_id):
    st, text = http("GET", f"{BASE}/api/skribls/{public_id}?for=wrap")
    return json.loads(text).get("skribl", {}) if st == 200 else {}


def goto(pg, path):
    browsing.goto(pg, BASE, path)
    pg.wait_for_timeout(900)
    pg.evaluate("() => { window.SkriblHints && window.SkriblHints.hide && window.SkriblHints.hide(); }")


def open_sheet(pg):
    pg.click("#postBtn")
    pg.wait_for_selector("#postSheet", state="visible")
    pg.wait_for_timeout(700)


def post(pg, title):
    pg.fill("#postTitleInput", title)
    with pg.expect_response(lambda r: r.request.method == "POST" and "/api/skribls" in r.url, timeout=30000) as got:
        pg.click("#postSubmitBtn")
    pg.wait_for_selector("#postDone:not([hidden])", timeout=30000)
    pg.wait_for_timeout(300)
    return got.value.json().get("id")


def pad(b):
    ctx = b.new_context(**PHONE)
    pg = ctx.new_page()
    goto(pg, "/")
    pg.evaluate("(d) => loadSkribl(d)", CAT)
    pg.wait_for_timeout(1200)
    return ctx, pg


def wrapped(pg, paper, way=None):
    """On an open sheet: Wrapping paper, a paper, and how it comes off."""
    pg.click("#postWrapMode button[data-mode=paper]")
    pg.wait_for_timeout(700)
    pg.click(f".post-wrap-tile[data-paper={paper}]")
    pg.wait_for_timeout(600)
    if way:
        pg.click(f"#postWrapOff button[data-off={way}]")
        pg.wait_for_timeout(400)


def post_pad(b, title, way):
    ctx, pg = pad(b)
    open_sheet(pg)
    wrapped(pg, "hearts", way)
    pid = post(pg, title)
    ctx.close()
    return pid


def wrapped_page(pg):
    """The page's player ready, and whether its paper is the button: a page
    without one reads as the rows' red, never as a crash."""
    pg.wait_for_function("() => !document.body.classList.contains('player-pending')", timeout=20000)
    try:
        pg.wait_for_selector(".canvas-wrap > .wrap-open", timeout=12000)
        there = True
    except Exception:
        there = False
    pg.wait_for_timeout(900)
    return there


def link(pg, pid):
    pg.goto(f"{BASE}/s/{pid}")
    return wrapped_page(pg)


def tap_paper(pg):
    """A tap on the paper away from its tag: the drawing's upper right."""
    r = pg.evaluate("() => { const r = document.getElementById('canvas').getBoundingClientRect();"
                    " return [r.left + r.width * 0.68, r.top + r.height * 0.32]; }")
    if pg.evaluate("() => matchMedia('(pointer: coarse)').matches"):
        pg.touchscreen.tap(*r)
    else:
        pg.mouse.click(*r)


def watch(pg, ms, act):
    pg.evaluate(WATCH, ms)
    act()
    pg.wait_for_function("() => window.__open && window.__open.done", timeout=ms + 20000)
    return pg.evaluate("() => window.__open")


def opening(o, ms, lead_of=LEAD):
    """What one opening did, from its frames."""
    log = o["log"]
    life = next((r["t"] for i, r in enumerate(log) if i and log[i - 1]["off"] and not r["off"]), None)
    began = next((r["t"] for r in log if r["nib"] or r["fill"] > 0), None)
    covs = [(r["t"], r["cov"] if r["off"] else 0.0) for r in log if r["off"] or (life is not None and r["t"] == life)]
    rate = max(((a[1] - b2[1]) / max(1, b2[0] - a[0]) for a, b2 in zip(covs, covs[1:])), default=None)
    part_way = sum(1 for r in log if r["off"] and 0.08 < r.get("cov", 0) < 0.92)
    unders = [r["under"] for r in log if "under" in r]
    return {"life": life, "began": began, "pace": round(rate * ms, 2) if rate is not None else None,
            "part_way": part_way, "under": unders, "z": [o["z0"], o["z1"]],
            "gone": not log[-1]["off"] and not log[-1]["btn"] and not log[-1]["img"],
            "first": log[0] if log else None, "lead": round(lead_of * ms)}


def lum(c):
    v = [float(x) for x in c[c.index("(") + 1:c.index(")")].split(",")[:3]]
    v = [x / 255 for x in v]
    v = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in v]
    return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]


def ratio(a, b2):
    la, lb = sorted((lum(a), lum(b2)), reverse=True)
    return round((la + 0.05) / (lb + 0.05), 2)


def over(fg, bg):
    """An rgba() painted over an opaque rgb()."""
    f = [float(x) for x in fg[fg.index("(") + 1:fg.index(")")].split(",")]
    g = [float(x) for x in bg[bg.index("(") + 1:bg.index(")")].split(",")[:3]]
    a = f[3] if len(f) > 3 else 1.0
    return "rgb(%s)" % ", ".join(str(round(f[i] * a + g[i] * (1 - a))) for i in range(3))


def tag_ok(r):
    edge = over(r["border"][2], r["bg"]) if r else None
    return (r and r["paper"] and all(abs(v) <= 0.5 for v in r["box"]) and r["mid"] and r["tag"] and r["inside"]
            and r["words"] == "Open" and r["name"] == "Open" and r["size"] == "14px" and r["weight"] == "600"
            and r["shadow"] == "none" and r["border"][:2] == ["1px", "solid"]
            and ratio(r["ink"], r["bg"]) >= 4.5 and ratio(edge, r["bg"]) >= 1.25)


with sync_playwright() as p:
    b = p.chromium.launch()
    ways = {}

    if part("sheet") or part("ways") or part("again") or part("rest") or part("scrub") or part("reduce") or part("keys"):
        print("\nTHE SHEET: Comes off, only with Wrapping paper; posted, the drawing carries it")
        ctx, pg = pad(b)
        open_sheet(pg)
        s0 = pg.evaluate(SHEET)
        wrapped(pg, "hearts")
        s1 = pg.evaluate(SHEET)
        pg.click("#postWrapOff button[data-off=lift]")
        pg.wait_for_timeout(400)
        s2 = pg.evaluate(SHEET)
        ways["lift"] = post(pg, "Opens by lifting")
        ctx.close()
        pay = payload_of(ways["lift"]) if ways.get("lift") else {}
        check("Comes off is the one pill, only with Wrapping paper: Lift, Slide, Peel, Unwrap, Peel chosen at first,"
              " every word whole at 402; Lift chosen is pressed and kept; posted, the drawing carries it",
              not s0["shown"] and s1["shown"] and s1["label"] == "Comes off"
              and s1["words"] == ["Lift", "Slide", "Peel", "Unwrap"] and s1["on"] == ["peel"] and s1["pressed"] == ["peel"]
              and s1["whole"] and s2["on"] == ["lift"] and s2["pressed"] == ["lift"] and s2["state"] == "lift"
              and (pay.get("wrap") or {}).get("paper") == {"see": 0, "ready": "hearts", "off": "lift"},
              {"A moment": s0["shown"], "paper": s1, "Lift": s2, "posted": pay.get("wrap")})
        for way in ("slide", "peel", "unwrap"):
            ways[way] = post_pad(b, f"Opens: {way}", None if way == "peel" else way)
        pay = payload_of(ways["peel"]) if ways.get("peel") else {}
        check("Peel left as it is carries no way at all: the post it always was",
              (pay.get("wrap") or {}).get("paper") == {"see": 0, "ready": "hearts"}, pay.get("wrap"))

    if part("sheet"):
        print("\nA DRAFT KEEPS HOW IT COMES OFF, AND WRAP IT AGAIN OPENS ON IT")
        ctx, pg = pad(b)
        open_sheet(pg)
        wrapped(pg, "stars", "slide")
        pg.evaluate("() => { const r = document.getElementById('postWrapSee'); r.value = '30';"
                    " r.dispatchEvent(new Event('input', { bubbles: true })); }")
        pg.wait_for_timeout(300)
        pg.keyboard.press("Escape")
        pg.wait_for_timeout(500)
        doc = pg.evaluate("() => { const d = serializeSkribl(); window.__doc = d; return d.wrap || null; }")
        pg.evaluate("() => resetAll()")
        pg.wait_for_timeout(600)
        fresh = pg.evaluate("() => { const s = SkriblWrapPaper.state(); return [s.name, s.see, s.off]; }")
        pg.evaluate("() => loadSkribl(window.__doc)")
        pg.wait_for_timeout(1200)
        open_sheet(pg)
        back = pg.evaluate(SHEET)
        ctx.close()
        again = None
        if ways.get("lift"):
            ctx, pg = pad(b)
            open_sheet(pg)
            wrapped(pg, "confetti", "unwrap")
            aid = post(pg, "To open again")
            goto(pg, f"/skribl-pad?wrap={aid}")
            pg.wait_for_selector("#postSheet.is-rewrap", state="visible", timeout=20000)
            pg.wait_for_timeout(900)
            a0 = pg.evaluate(SHEET)
            pg.click("#postWrapOff button[data-off=lift]")
            pg.wait_for_timeout(400)
            with pg.expect_response(lambda r: r.request.method == "PUT" and "/wrap" in r.url, timeout=30000):
                pg.click("#postSubmitBtn")
            pg.wait_for_timeout(600)
            ctx.close()
            again = {"opened on": a0["on"], "saved": (payload_of(aid).get("wrap") or {}).get("paper")}
        check("a draft keeps how its paper comes off (Slide, at 30%), a new drawing starts with no paper, solid, on"
              " Peel, and the draft opened again is Slide on its sheet; Wrap it again opens on the post's way (Unwrap)"
              " and saves another (Lift)",
              doc and doc.get("paper") == {"see": 30, "ready": "stars", "off": "slide"} and fresh == [None, 0, "peel"]
              and back["on"] == ["slide"] and back["state"] == "slide"
              and again and again["opened on"] == ["unwrap"]
              and again["saved"] == {"see": 0, "ready": "confetti", "off": "lift"},
              {"draft": doc, "new": fresh, "reopened": back["on"], "again": again})

    if part("server"):
        print("\nTHE SERVER: how it comes off is one of the four")
        pic = "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg=="
        ctx = b.new_context(**PHONE)
        pg = ctx.new_page()
        goto(pg, "/")
        api = """(b) => fetch(SKRIBL_API_BASE, { method: 'POST', credentials: 'same-origin',
          headers: Object.assign({ 'Content-Type': 'application/json' }, window.SKRIBL_CSRF_TOKEN ? { 'X-Skribl-CSRF': SKRIBL_CSRF_TOKEN } : {}),
          body: JSON.stringify(b) }).then(async r => [r.status, await r.json().catch(() => null)])"""
        made = {}
        for name, off in (("sideways", "sideways"), ("a list", ["lift"]), ("Unwrap", "unwrap"), ("Peel", "peel")):
            st, body = pg.evaluate(api, dict(CAT, title="Off " + name,
                                             wrap={"paper": {"see": 0, "ready": "kraft", "off": off}}, wrapPaper=pic))
            made[name] = [st, (payload_of(body["id"]).get("wrap") if st == 201 else (body or {}).get("error"))]
        ctx.close()
        check("a way that is not one of the four, or a list for one, is refused (400, never 500); Unwrap is kept and"
              " Peel, the way until the artist picks, is kept as none",
              made["sideways"][0] == 400 and made["a list"][0] == 400
              and made["Unwrap"] == [201, {"paper": {"see": 0, "ready": "kraft", "off": "unwrap"}}]
              and made["Peel"] == [201, {"paper": {"see": 0, "ready": "kraft"}}], made)

    if part("rest") and ways.get("peel"):
        print("\nTHE PAPER IS THE BUTTON: at rest, light and dark, phone and desk")
        rest = {}
        for name, opts, scheme in (("phone", PHONE, "light"), ("phone, dark", PHONE, "dark"), ("desk", DESK, "light")):
            ctx = b.new_context(color_scheme=scheme, **opts)
            pg = ctx.new_page()
            link(pg, ways["peel"])
            rest[name] = pg.evaluate(REST)
            ctx.close()
        light, dark = rest["phone"], rest["phone, dark"]
        check("at rest the paper is the button: its box is the drawing's, a tap anywhere lands on it and nothing else"
              " is over the paper; the Open tag is painted in its corner, Open its name, 14px 600, its ink and its"
              " edge clear on its own ground, no shadow; on a phone and a desk",
              tag_ok(light) and tag_ok(rest["desk"]),
              {k: (v and dict(v, contrast=ratio(v["ink"], v["bg"]), edge=ratio(over(v["border"][2], v["bg"]), v["bg"])))
               for k, v in rest.items()})
        check("in dark the tag is the paper's, not the page's: the same warm white and dark ink",
              tag_ok(dark) and dark["bg"] == light["bg"] and dark["ink"] == light["ink"],
              {"dark": dark and [dark["bg"], dark["ink"]], "light": light and [light["bg"], light["ink"]]})

    if part("ways"):
        print("\nIT COMES OFF THE ARTIST'S WAY, READ ON EVERY FRAME")
        got = {}
        for way in ("lift", "slide", "peel", "unwrap"):
            if not ways.get(way):
                continue
            ctx = b.new_context(**PHONE)
            pg = ctx.new_page()
            link(pg, ways[way])
            o = watch(pg, MS[way] + 700, lambda: tap_paper(pg))
            got[way] = opening(o, MS[way])
            ctx.close()
        for way, g in got.items():
            ms = MS[way]
            check(f"{way.title()}: a tap on the paper takes it off in its own time ({ms} ms), gliding, and the drawing"
                  f" begins a third of the way in ({round(LEAD * ms)} ms); the nib under the paper until it has gone,"
                  " then back on top",
                  g["life"] is not None and ms - 40 <= g["life"] <= ms + 300
                  and g["began"] is not None and LEAD * ms - 40 <= g["began"] <= LEAD * ms + 220
                  and g["pace"] is not None and g["pace"] <= PACE and g["part_way"] >= 6
                  and g["under"] and all(g["under"]) and g["z"][0] == g["z"][1] and g["gone"],
                  {k: v for k, v in g.items() if k != "first"})
        check("all four ways were opened and read", len(got) == 4, sorted(got))

    if part("again") and ways.get("slide"):
        print("\nONCE OPEN, IT STAYS OPEN; WRAPPED EVERY VISIT")
        ctx = b.new_context(**PHONE)
        pg = ctx.new_page()
        link(pg, ways["slide"])
        tap_paper(pg)
        pg.wait_for_timeout(MS["slide"] + 600)
        opened = pg.evaluate("() => !!document.querySelector('.wrap-paper, .wrap-open, .wrap-off')")
        o = watch(pg, 900, lambda: pg.click("#playerRestartBtn"))
        restart = {"paper": any(r["off"] or r["btn"] or r["img"] for r in o["log"]),
                   "began": next((r["t"] for r in o["log"] if r["nib"] or r["fill"] > 0), None)}
        pg.evaluate("() => window.__skriblPlayerSeek(0.4)")
        pg.wait_for_timeout(500)
        scrubbed = pg.evaluate("() => !!document.querySelector('.wrap-paper, .wrap-open, .wrap-off')")
        pg.reload()
        wrapped_page(pg)
        again = pg.evaluate("() => [!!document.querySelector('.canvas-wrap > .wrap-paper'), !!document.querySelector('.wrap-open-tag')]")
        ctx.close()
        check("once open it stays open: Watch again plays the drawing alone and at once, a scrub too",
              not opened and not restart["paper"] and restart["began"] is not None and restart["began"] <= 250
              and not scrubbed,
              {"after the opening": opened, "Watch again": restart, "a scrub": scrubbed})
        check("wrapped every visit: the page loaded again is wrapped again, its Open tag back", again == [True, True], again)

    if part("scrub") and ways.get("unwrap"):
        print("\nA SCRUB BEFORE OPENING: the paper goes in a moment, nothing waits")
        ctx = b.new_context(**PHONE)
        pg = ctx.new_page()
        link(pg, ways["unwrap"])
        pg.evaluate(WATCH, 900)
        pg.evaluate("() => { window.__open.t0 = performance.now(); window.__skriblPlayerSeek(0.5); }")
        pg.wait_for_function("() => window.__open.done", timeout=20000)
        o = pg.evaluate("() => window.__open")
        g = opening(o, QUICK, 0)
        bar = o["log"][0]["fill"] if o["log"] else None
        ctx.close()
        check("a scrub before the paper is opened lets it go in a moment (about 0.2 s), and the drawing is where it was"
              " taken at once: nothing waits",
              g["life"] is not None and g["life"] <= QUICK + 300 and bar is not None and abs(bar - 50) < 0.6 and g["gone"],
              {"paper's life": g["life"], "bar at the first frame": bar})

    if part("reduce") and ways.get("unwrap"):
        print("\nREDUCE MOTION: every way is a fade")
        ctx = b.new_context(reduced_motion="reduce", **PHONE)
        pg = ctx.new_page()
        link(pg, ways["unwrap"])
        o = watch(pg, FADE + 700, lambda: tap_paper(pg))
        g = opening(o, FADE)
        mid = [round(r["reach"], 3) for r in o["log"] if r["off"] and 0.15 < r.get("cov", 0) < 0.85]
        ctx.close()
        check("with Reduce Motion, Unwrap is a fade: every part of the paper still there, fainter, until it has gone,"
              " in about 0.4 s; the drawing begins a third of the way in",
              g["life"] is not None and FADE - 40 <= g["life"] <= FADE + 300
              and g["began"] is not None and LEAD * FADE - 40 <= g["began"] <= LEAD * FADE + 220
              and len(mid) >= 3 and min(mid) >= 0.97 and g["gone"],
              {"life": g["life"], "began": g["began"], "reach part-way": mid})

    if part("keys") and ways.get("peel"):
        print("\nTHE KEYBOARD: Tab reaches the paper, Enter opens it, the keyboard goes on to Pause")
        ctx = b.new_context(**DESK)
        pg = ctx.new_page()
        link(pg, ways["peel"])
        on = False
        for _ in range(20):
            pg.keyboard.press("Tab")
            if pg.evaluate("() => document.activeElement && document.activeElement.classList.contains('wrap-open')"):
                on = True
                break
        # The ring is the page's own focus ring (--focus-ring, the accent in
        # both themes: same role, same token), read off the page, not typed in.
        ring = pg.evaluate("""() => { const s = getComputedStyle(document.activeElement);
          const i = document.createElement('i'); i.style.color = 'var(--focus-ring)'; document.body.appendChild(i);
          const own = getComputedStyle(i).color; i.remove();
          return [s.outlineStyle, s.outlineWidth, s.outlineColor, own]; }""") if on else None
        rgb = [int(v) for v in ring[3][ring[3].index("(") + 1:ring[3].index(")")].split(",")[:3]] if ring else [0, 0, 0]
        shot = None
        if on:
            bx = pg.locator(".wrap-open").bounding_box()
            png = pg.screenshot(clip={"x": bx["x"], "y": bx["y"], "width": bx["width"], "height": 6})
            shot = pg.evaluate("""([b64, rgb]) => new Promise(res => { const im = new Image(); im.onload = () => {
              const c = document.createElement('canvas'); c.width = im.width; c.height = im.height; const x = c.getContext('2d');
              x.drawImage(im, 0, 0); const d = x.getImageData(0, 0, c.width, c.height).data; let n = 0;
              const [r, g, b] = rgb;
              for (let i = 0; i < d.length; i += 4) if (Math.abs(d[i] - r) < 30 && Math.abs(d[i + 1] - g) < 30 && Math.abs(d[i + 2] - b) < 30) n++;
              res(n / (c.width * c.height)); }; im.src = 'data:image/png;base64,' + b64; })""",
                               [__import__("base64").b64encode(png).decode(), rgb])
        o = watch(pg, MS["peel"] + 500, lambda: pg.keyboard.press("Enter")) if on else None
        after = pg.evaluate("""() => { const a = document.activeElement, p = document.getElementById('playerPlayBtn');
          return [a === p, (p.getAttribute('aria-label') || p.textContent).trim()]; }""") if on else None
        ctx.close()
        g = opening(o, MS["peel"]) if o else {}
        check("Tab reaches the paper and its ring is painted (3px, the page's focus ring); Enter opens it, and the"
              " keyboard goes on to Play, which now says Pause",
              on and ring[:2] == ["solid", "3px"] and ring[2] == ring[3] and shot is not None and shot >= 0.3
              and g.get("life") is not None and abs(g["life"] - MS["peel"]) <= 300
              and after and after[0] and after[1].lower().startswith("pause"),
              {"reached": on, "ring": ring, "ring painted": shot, "life": g.get("life"), "after": after})

    if part("flip"):
        print("\nFLIP: posted in Unwrap from its own sheet, opened the same")
        ctx = b.new_context(**PHONE)
        pg = ctx.new_page()
        goto(pg, "/flip")
        pg.set_input_files("#draftInput", str(WAVE))
        pg.wait_for_timeout(1200)
        open_sheet(pg)
        fs = None
        pg.click("#postWrapMode button[data-mode=paper]")
        pg.wait_for_timeout(700)
        fs = pg.evaluate(SHEET)
        pg.click("#postWrapOff button[data-off=unwrap]")
        pg.wait_for_timeout(400)
        fid = post(pg, "A Flip that unwraps")
        ctx.close()
        fpay = payload_of(fid) if fid else {}
        g, rest = {}, None
        if fid:
            ctx = b.new_context(**PHONE)
            pg = ctx.new_page()
            link(pg, fid)
            rest = pg.evaluate(REST)
            o = watch(pg, MS["unwrap"] + 700, lambda: tap_paper(pg))
            g = opening(o, MS["unwrap"])
            ctx.close()
        ms = MS["unwrap"]
        check("Flip's sheet has the same Comes off; posted in Unwrap it carries it, and its link page is the paper"
              " as the button, Unwrap in its own time, the Flip beginning a third of the way in",
              fs and fs["shown"] and fs["words"] == ["Lift", "Slide", "Peel", "Unwrap"] and fs["on"] == ["peel"]
              and (fpay.get("wrap") or {}).get("paper", {}).get("off") == "unwrap" and tag_ok(rest)
              and g.get("life") is not None and ms - 40 <= g["life"] <= ms + 300
              and g.get("began") is not None and LEAD * ms - 40 <= g["began"] <= LEAD * ms + 220
              and g.get("pace") is not None and g["pace"] <= PACE and g.get("part_way", 0) >= 6,
              {"sheet": fs, "wrap": fpay.get("wrap"), "opening": {k: v for k, v in g.items() if k != "first"}})

    b.close()

bad = [r for r in results if not r[0]]
print(f"\n{'=' * 62}\n{len(results) - len(bad)}/{len(results)} passed"
      + ("" if not bad else "  FAILURES: " + ", ".join(r[1] for r in bad)))
sys.exit(1 if bad or not results else 0)
