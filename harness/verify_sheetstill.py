#!/usr/bin/env python3
"""The Post sheet holds still while you choose (the owner, Dec 9).

THE OWNER, Dec 9, with a screenshot of the Post sheet on a Windows desk in
dark: "the sliders on this menu don't glide, they jump. also it seems that
each change changes the height of the menu, so while the pill selector is
sliding the menu is changing height for each different selection. also, when
you select speed, the selector stays on fit but the speeds open up below";
then "on this menu every choice changes the height and none of them are
smooth... a fix must fix all of them by either fixing the height, or some
other way"; then "All yes, go" to the mock's C, "B on a phone, A on a desk"
(DECISIONS.md, "The Post sheet holds still").

WHAT IS ASKED, READ ON EVERY ANIMATION FRAME, BY REAL CLICKS
  * A DESK (1280x744 in dark, the owner's): the sheet's top and the pill you
    tap never move while you choose (Speed, a speed, Auto, Wrapping paper, A
    moment); Post rides the sheet's foot, gliding; what each choice shows or
    takes away glides; and nothing is left to go at once after the glide.
  * A PHONE (402x874, touch): the sheet takes the screen's room, 12px clear
    of its top, and keeps it: its top, the pill you tap and Post never move.
  * FLIP, on both: its Wrap row the same (it has no speeds).
  * SPEED TAKES THE PILL: tapped, the pill and its state on Speed and the
    line "Pick a speed."; closed without a pick, both back; a speed picked,
    kept, in its own words.
  * THE SCROLLBAR'S ROOM: where a bar takes room (this Chromium with its bars
    shown, as Windows draws them), the sheet keeps it: at rest every row
    sits where it sits with no bar, and a bar that comes (Wrapping paper,
    on a window the sheet just fits) or goes (A moment) moves nothing
    sideways.
  * AGAIN: scrolled down, closed and opened again, it opens at its head.
  * POSTED, FROM A SHEET THAT HELD ITS TOP: it glides to the window's centre,
    where Posted always stood, its top over frames.
  * AT THE INSTANT OF THE TAP: each part that folds sets out from where it
    stands (its height, margins and padding as they were).
  * UNDER REDUCE MOTION: each change at once, and the top still held.
Every row was shown red in a copy of the tree with its part broken alone
(DECISIONS.md lists the breaks).
"""
import os
import sys

from assertions import make_check
import browsing
import waits

try:
    from playwright.sync_api import sync_playwright
except ImportError as exc:
    print(f"SUITE-SKIPPED: {exc}")
    print("No assertions were executed. This is NOT evidence the Post sheet holds still.")
    raise SystemExit(77)

BASE = os.environ.get("SKRIBL_BASE", "http://127.0.0.1:5001")
PART = [p for p in (os.environ.get("SHEETSTILL_PART") or "").split(",") if p]
results = []
check = make_check(results, with_detail=True)
# THE DESK the choices are walked on has room for the foot to move (the Pad's own sheet, title and caption and
# all, opens at the window's edge on a 744px one and 9px short of it on a 960px one); the owner's 744px is the
# bar's row's, and Make's own sheet there is verify_socialart's section 7.
DESK = dict(viewport={"width": 1280, "height": 1200}, device_scale_factor=1)
# THE BAR'S WINDOW: the Pad's own sheet just fits at rest, so Wrapping paper brings the bar and A moment takes it.
# 1100 since Plays (Dec 20) put its row under the speed's: at 1000 the sheet no longer fit at rest (1014 in 976,
# DejaVu Sans; 1022 in Inter), and the bar was there before Wrapping paper was asked to bring it.
BARS = dict(viewport={"width": 1280, "height": 1100}, device_scale_factor=1)
PHONE = dict(viewport={"width": 402, "height": 874}, device_scale_factor=1, is_mobile=True, has_touch=True)
ED = {"Pad": ("/skribl-pad", "#canvas"), "Flip": ("/flip", "#pad")}


def part(name):
    return not PART or name in PART


def sheet_open(b, ed, screen, scheme="light", reduced=False):
    """The editor with three lines drawn and its Post sheet open, settled."""
    path, canvas = ED[ed]
    kw = {"reduced_motion": "reduce"} if reduced else {}
    pg = b.new_page(color_scheme=scheme, **({"desk": DESK, "bars": BARS}.get(screen, PHONE)), **kw)
    pg.__errs = []
    pg.on("pageerror", lambda e: pg.__errs.append(str(e)))
    browsing.goto(pg, BASE, path)
    pg.evaluate("() => window.SkriblHints && window.SkriblHints.hide()")
    r = pg.evaluate("(s) => { const b = document.querySelector(s).getBoundingClientRect(); return { x: b.x, y: b.y }; }", canvas)
    for s in range(3):
        x0, y0 = r["x"] + 40 + s * 30, r["y"] + 50 + s * 30
        pg.mouse.move(x0, y0); pg.mouse.down()
        for k in range(12):
            pg.mouse.move(x0 + k * 8, y0 + k * 3); pg.wait_for_timeout(16)
        pg.mouse.up(); pg.wait_for_timeout(120)
    if canvas == "#canvas":
        pg.click("#recordBtn"); pg.wait_for_timeout(500)   # the Pad keeps Post back until the take is done
    pg.click("#postBtn")
    pg.wait_for_function("() => document.getElementById('postOverlay').classList.contains('open')", timeout=5000)
    pg.wait_for_timeout(700)
    return pg


# Read on every animation frame: the sheet, Post, each pill's top and width, from before a click to well after it.
# EACH FRAME CARRIES ITS OWN TIME (`t`: what requestAnimationFrame hands over), and beside it the clock when the
# reader's turn came (`at`). A glide is where its frame's time puts it, whenever that frame is read: the papers are
# set gliding in a task of 5ms here, and the frame that task runs into is read late by as much (10ms on a quiet
# box) while its own time, which is when the glide sets out, stays where it was. Judged by `at`, a runner on which
# that one read came 40ms late showed a glide "ahead of itself" from its first frame on, and the row was red with
# nothing gone at once (main after #1515, Dec 24: Wrapping paper's content on the Pad's phone; made to happen
# here with that task held up 40ms: 0.03 to 0.29 over the line by `at`, on its curve to the hundredth by `t`).
REC = r"""() => { const d = document, t0 = performance.now(), R = v => Math.round(v * 100) / 100;
  window.__ss = []; window.__ssOn = true; window.__ssClick = null;
  d.addEventListener('click', () => { if (window.__ssClick == null) window.__ssClick = R(performance.now() - t0); }, true);
  const sh = d.getElementById('postSheet'), btn = d.getElementById('postSubmitBtn');
  const pill = id => { const g = d.getElementById(id); if (!g || !g.getClientRects().length) return null;
    const r = g.getBoundingClientRect(); return [R(r.top), R(r.left), R(r.width)]; };
  // THE ROWS BELOW every change: the last of the fields, read where it stands (a desk's sheet glides its own height
  // and its body fills it, so its whole height alone can hide a hop of what is under the change).
  const last = () => { const k = [...sh.querySelectorAll('.post-fields > *')].filter(e => e.getClientRects().length); return k.length ? k[k.length - 1] : btn; };
  const tick = (ft) => { if (!window.__ssOn) return; const r = sh.getBoundingClientRect();
    window.__ss.push({ t: R(ft - t0), at: R(performance.now() - t0), top: R(r.top), h: R(r.height), content: sh.scrollHeight, cw: sh.clientWidth,
                       post: R(btn.getBoundingClientRect().top), below: R(last().getBoundingClientRect().top),
                       fields: R(sh.querySelector('.post-fields').getBoundingClientRect().height),
                       as: pill('postAs'), wrap: pill('postWrapMode'), speed: pill('postSpeedSeg') });
    requestAnimationFrame(tick); };
  requestAnimationFrame(tick); }"""


def frames(pg, sel, after=900):
    # In view first, as a person scrolls to what they tap: the frames read the choice, not the scroll to it.
    pg.locator(sel).scroll_into_view_if_needed()
    pg.wait_for_timeout(150)
    pg.evaluate(REC)
    pg.wait_for_timeout(120)
    pg.click(sel)
    pg.wait_for_timeout(after)
    return pg.evaluate("() => { window.__ssOn = false; return { v: window.__ss, click: window.__ssClick }; }")


def still(xs):
    xs = [x for x in xs if x is not None]
    return bool(xs) and max(xs) - min(xs) < 0.5


def ease(x, curve=(0.2, 0.7, 0.2, 1.0)):
    """The sheet's own glide curve, cubic-bezier(0.2, 0.7, 0.2, 1), at x of its 0.38s."""
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    x1, y1, x2, y2 = curve
    bez = lambda t, p1, p2: 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t ** 2 * p2 + t ** 3  # noqa: E731
    lo, hi = 0.0, 1.0
    for _ in range(40):   # bisect for the t whose x is x
        mid = (lo + hi) / 2
        if bez(mid, x1, x2) < x:
            lo = mid
        else:
            hi = mid
    return bez((lo + hi) / 2, y1, y2)


def ontime(rec, key, least, ms=380):
    """Went at least `least`, and never further along than the sheet's own glide allows for the time since it set
    out (with a fifth to spare). Read against time, not the count of frames: a slow frame on a busy box shows a
    glide further along, which is allowed; a change that went at once is all the way there on its first frame,
    which a glide never is. It set out with the last frame before it first moved, AT THAT FRAME'S OWN TIME (`t`,
    REC above): a glide begun in a frame is at its start in it and takes that frame's time as its own."""
    how = along(rec, key, least, ms)
    return how is not None and how[0] <= 0


def along(rec, key, least, ms=380):
    """How near the line `ontime` draws a change came: (the most any frame was further along than the glide
    allows, as a share of the whole way; that frame's share; the time since it set out, ms; its number). None
    where there is nothing to judge: it went less than `least`, or was moving on the very first frame read."""
    v = rec["v"]
    a, z = v[0][key], v[-1][key]
    span = abs(z - a)
    if span < least:
        return None
    first = next((i for i, f in enumerate(v) if abs(f[key] - a) >= 0.5), None)
    if first is None or first == 0:
        return None
    t0 = v[first - 1]["t"]
    over, i = max((abs(f[key] - a) / span - (ease((f["t"] - t0) / ms) + 0.2), i) for i, f in enumerate(v) if i >= first)
    return (round(over, 4), round(abs(v[i][key] - a) / span, 3), round(v[i]["t"] - t0, 1), i)


def backwards(rec, key):
    """Steps against the way it goes, 1px or more: a fold that set out the wrong way first."""
    xs = [f[key] for f in rec["v"]]
    way = xs[-1] - xs[0]
    if abs(way) < 1:
        return []
    return [round(y - x, 2) for x, y in zip(xs, xs[1:]) if (y - x) * way < 0 and abs(y - x) >= 1]


def lone_jumps(rec, key):
    """Steps that went at once: 2px or more in one frame with stillness on both sides (under half a pixel the
    frame before, and the TWO after). A glide's first frame has its next step after it; the speeds' fold that
    ended 10px short and then went (their own padding and line) is one of these, at the glide's end.
    TWO AFTER, since a glide may set out again: the papers' second step (their picture, then the tune's row) turns
    the first one's glide from where it stands, and a glide set going between two frames is at its start in the
    next, so a second step that comes just after the first frame reads 0, 55, 0, 76, 64... with nothing gone at
    once. (Red on GitHub Dec 29, sliding the name's run, PostgreSQL 10: 54.61px, one ordinary first step of that
    glide; made to happen here by handing the picture over in a task after the first frame.)
    AND ONLY OF A FRAME THAT CAME IN GOOD TIME: a page held up for longer than the glide lasts has all of it in the
    one frame that comes after, and nothing hopped. (Red on GitHub the same evening, "2x", 64px; made to happen here
    with the page held up 430ms as the glide sets out. A glide taken away altogether is red all the same.)"""
    xs = [f[key] for f in rec["v"]]
    took = [0.0] + [b["t"] - a["t"] for a, b in zip(rec["v"], rec["v"][1:])]
    st = [0.0] + [abs(y - x) for x, y in zip(xs, xs[1:])] + [0.0, 0.0]
    return [round(st[i], 2) for i in range(1, len(st) - 2) if st[i] >= 2 and max(st[i - 1], st[i + 1], st[i + 2]) < 0.5 and took[i] < 300]


def col(rec, key, i=None):
    return [(f[key][i] if (i is not None and f[key]) else (None if i is not None else f[key])) for f in rec["v"]]


CHOICES = [  # what is tapped, the pill it is in, whether it changes the sheet's height
    ("Speed", "#postSpeedPick", "speed", True), ("2x", "#postSpeedChips button[data-rate='2']", "speed", True),
    ("Auto", "#postSpeedSeg button[data-speed=auto]", "speed", False),
    ("Wrapping paper", "#postWrapMode button[data-mode=paper]", "wrap", True),
    ("A moment", "#postWrapMode button[data-mode=moment]", "wrap", True)]


def walk(pg, ed):
    """Each choice, read on every frame: what held, what glided, what was left."""
    out = {}
    for name, sel, pill, grows in CHOICES:
        if pill == "speed" and ed == "Flip":
            continue
        browsing.post_row(pg, pill)      # (its row, of the sheet's five, up first: lib/postchoices.js)
        rec = frames(pg, sel)
        # WHAT THE CHOICES CHANGE is the fields' box: the sheet's whole height cannot go under the one height a
        # phone keeps (Flip's papers grow a while unseen in it, then it races to catch up).
        lone = (lone_jumps(rec, "fields") + lone_jumps(rec, "post") + lone_jumps(rec, "below")
                + backwards(rec, "fields") + backwards(rec, "below"))
        # ("along" first of what a red row prints: the frame nearest the line, as `along` gives it. The first red on
        # main had "content: False" and then sixty-two readings of Post's top, cut off before any number.)
        out[name] = {"top": still(col(rec, "top")), "pill": still(col(rec, pill, 0)), "grows": grows,
                     "content": ontime(rec, "fields", 20) if grows else None,
                     "along": along(rec, "fields", 20) if grows else None,
                     "done": not lone, "lone": lone, "frames": len(rec["v"]),
                     "post_ontime": ontime(rec, "post", 8), "post": col(rec, "post")}
        pg.wait_for_timeout(200)
        if name == "Wrapping paper":
            # The papers arrive in two steps (the paper's own picture, then its tune's row): wait for the second,
            # so A moment always tidies the tune's row away first (the fold that once set out from past whole).
            pg.wait_for_function("() => { const t = document.getElementById('postWrapTune'); return !!t && !t.hidden; }",
                                 timeout=4000)
            pg.wait_for_timeout(500)
    return out


with sync_playwright() as p:
    b = p.chromium.launch()

    # 1 AND 2. THE TOP HOLDS STILL ON A DESK; THE SCREEN'S ROOM ON A PHONE: the Pad and Flip.
    for ed in ("Pad", "Flip"):
        if part("desk"):
            print(f"\nTHE TOP HOLDS STILL ON A DESK — {ed}")
            pg = sheet_open(b, ed, "desk", "dark")
            seen = walk(pg, ed)
            bad = {k: v for k, v in seen.items() if not (v["top"] and v["pill"])}
            check(f"{ed}, a desk: the sheet's top and the pill you tap never move while you choose ("
                  + ", ".join(seen) + ")", len(seen) >= 2 and not bad, str(bad or {k: v["frames"] for k, v in seen.items()})[:600])
            moved = {k: round(abs(v["post"][-1] - v["post"][0]), 1) for k, v in seen.items()}
            bad = {k: v["post"][::3] for k, v in seen.items() if moved[k] >= 8 and not v["post_ontime"]}
            check(f"{ed}, a desk: Post rides the sheet's foot, gliding, never in one frame, as far as the window"
                  f" lets it (moved {moved})", max(moved.values()) >= 8 and not bad, str(bad)[:600])
            bad = {k: {kk: vv for kk, vv in v.items() if kk != "post"} for k, v in seen.items() if v["grows"] and not (v["content"] and v["done"])}
            check(f"{ed}, a desk: what each choice shows or takes away glides, and nothing goes at once, at its"
                  " start or its end", not bad, str(bad)[:600])
            check(f"{ed}, a desk: no page errors", not pg.__errs, "; ".join(pg.__errs[:2]))
            pg.close()
        if part("phone"):
            print(f"\nTHE SCREEN'S ROOM ON A PHONE — {ed}")
            pg = sheet_open(b, ed, "phone")
            room = pg.evaluate("() => [document.getElementById('postSheet').getBoundingClientRect().top, innerHeight,"
                               " document.getElementById('postSheet').getBoundingClientRect().height]")
            check(f"{ed}, a phone: the sheet takes the screen's room, 12px clear of its top",
                  abs(room[0] - 12) < 1 and abs(room[2] - (room[1] - 12)) < 1, str(room))
            seen = walk(pg, ed)
            bad = {k: v for k, v in seen.items() if not (v["top"] and v["pill"] and still(v["post"]))}
            check(f"{ed}, a phone: its top, the pill you tap and Post never move while you choose ("
                  + ", ".join(seen) + ")", len(seen) >= 2 and not bad, str(bad)[:600])
            bad = {k: {kk: vv for kk, vv in v.items() if kk != "post"} for k, v in seen.items() if v["grows"] and not (v["content"] and v["done"])}
            check(f"{ed}, a phone: what each choice shows or takes away glides, and nothing is left to go at once",
                  not bad, str(bad)[:600])
            check(f"{ed}, a phone: no page errors", not pg.__errs, "; ".join(pg.__errs[:2]))
            pg.close()

    # 2b. AT THE INSTANT OF THE TAP each part a choice folds or grows sets out from where it stands: its height, its
    # margins and its padding what they were a moment before (read in the click's own task, where the fold's first
    # keyframe is all there is). The papers are tidied inside before they fold (the tune's row goes), and a fold
    # reckoned against that smaller size set its margin out 2.1px at once; the speeds' 6px margin set to nothing.
    INSTANT = r"""([sel, ids]) => { const read = () => ids.map(id => { const e = document.getElementById(id);
        if (!e || !e.getClientRects().length) return null; const cs = getComputedStyle(e), r = v => Math.round(parseFloat(v) * 10) / 10;
        return [r(e.getBoundingClientRect().height), r(cs.marginTop), r(cs.marginBottom), r(cs.paddingTop), r(cs.paddingBottom)]; });
      const before = read(); document.querySelector(sel).click(); const at = read();
      return ids.map((id, i) => [id, before[i], at[i]]).filter(x => x[1] && x[2] && x[1].some((v, k) => Math.abs(v - x[2][k]) >= 0.5)); }"""
    if part("instant"):
        print("\nAT THE INSTANT OF THE TAP")
        moved = {}
        for ed, screen in (("Pad", "phone"), ("Flip", "phone"), ("Pad", "desk")):
            pg = sheet_open(b, ed, screen)
            wrap_ids = pg.evaluate("() => [...document.getElementById('postWrap').children].map(c => c.id).filter(Boolean)")
            pg.click("#postWrapMode button[data-mode=paper]")
            pg.wait_for_function("() => { const t = document.getElementById('postWrapTune'); return !!t && !t.hidden; }", timeout=4000)
            pg.wait_for_timeout(600)
            moved[f"{ed} {screen}, A moment"] = pg.evaluate(INSTANT, ["#postWrapMode button[data-mode=moment]", wrap_ids])
            pg.wait_for_timeout(700)
            if ed == "Pad":
                browsing.post_row(pg, "speed")
                pg.click("#postSpeedPick"); pg.wait_for_timeout(700)
                moved[f"{ed} {screen}, 2x"] = pg.evaluate(INSTANT, ["#postSpeedChips button[data-rate='2']", ["postSpeedChips", "postSpeedHint"]])
            pg.close()
        check("at the instant of the tap, each part a choice folds sets out from where it stands: its height, margins"
              " and padding as they were (A moment, the papers tidied inside first; a speed picked), a phone and a desk",
              len(moved) == 5 and not any(moved.values()), str({k: v for k, v in moved.items() if v} or list(moved)))

    # 3. SPEED TAKES THE PILL (the Pad; Flip has no speeds).
    if part("speed"):
        print("\nSPEED TAKES THE PILL")
        pg = sheet_open(b, "Pad", "desk")
        READ = r"""() => { const d = document, seg = d.getElementById('postSpeedSeg'), pick = d.getElementById('postSpeedPick');
          const on = [...seg.querySelectorAll('button')].filter(x => x.classList.contains('on'));
          const sl = seg.querySelector('.seg-slider').getBoundingClientRect();
          return { on: on.map(x => x.dataset.speed || x.id), pressed: [...seg.querySelectorAll('button')].filter(x => x.getAttribute('aria-pressed') === 'true').length,
                   pill: on.length === 1 && Math.abs(sl.left - on[0].getBoundingClientRect().left) < 1 && Math.abs(sl.width - on[0].getBoundingClientRect().width) < 1,
                   word: pick.textContent.trim(), open: !d.getElementById('postSpeedChips').hidden, expanded: pick.getAttribute('aria-expanded'),
                   line: d.getElementById('postSpeedHint').textContent }; }"""
        steps = {}
        browsing.post_row(pg, "speed")
        for name, sel in (("Speed", "#postSpeedPick"), ("closed", "#postSpeedPick"), ("Speed again", "#postSpeedPick"),
                          ("2x", "#postSpeedChips button[data-rate='2']"), ("Auto", "#postSpeedSeg button[data-speed=auto]")):
            pg.click(sel)
            pg.wait_for_timeout(700)
            steps[name] = pg.evaluate(READ)
        s = steps
        check("tapped, Speed takes the pill as the speeds open: it alone is on and pressed, the pill on it, the line"
              " \"Pick a speed.\"",
              s["Speed"]["on"] == ["pick"] and s["Speed"]["pressed"] == 1 and s["Speed"]["pill"]
              and s["Speed"]["open"] and s["Speed"]["expanded"] == "true" and s["Speed"]["line"] == "Pick a speed.", str(s["Speed"]))
        check("...closed without a pick, the pill and the line go back to the choice as it was (Auto)",
              s["closed"]["on"] == ["auto"] and s["closed"]["pill"] and not s["closed"]["open"]
              and s["closed"]["expanded"] == "false" and s["closed"]["line"].startswith("As drawn if it took under a minute"),
              str(s["closed"]))
        check("...a speed picked: the speeds close, Speed keeps the pill and says it (2x), the line its own words",
              s["2x"]["on"] == ["pick"] and s["2x"]["pill"] and not s["2x"]["open"] and s["2x"]["word"] == "2×"
              and s["2x"]["line"] == "At 2×. Anyone watching can change it.", str(s["2x"]))
        check("...and Auto takes it back, Speed saying Speed again",
              s["Auto"]["on"] == ["auto"] and s["Auto"]["pill"] and s["Auto"]["word"] == "Speed", str(s["Auto"]))
        pg.close()

    # 4. POSTED, FROM A SHEET THAT HELD ITS TOP: to the window's centre, over frames.
    if part("posted"):
        print("\nPOSTED, FROM A SHEET THAT HELD ITS TOP")
        pg = sheet_open(b, "Pad", "desk", "dark")
        browsing.post_row(pg, "speed")
        pg.click("#postSpeedPick"); pg.wait_for_timeout(700)   # taller than it opened: held, it is not centred
        held = pg.evaluate("() => document.getElementById('postSheet').classList.contains('is-held')")
        rec = frames(pg, "#postSubmitBtn", after=3500)
        tops = col(rec, "top")
        end = pg.evaluate("() => { const r = document.getElementById('postSheet').getBoundingClientRect();"
                          " return [r.top, r.height, innerHeight, document.getElementById('postSheet').classList.contains('is-posted'),"
                          " document.getElementById('postCardMedia').style.getPropertyValue('--room')]; }")
        centred = abs(end[0] - (end[2] - end[1]) / 2) < 1.5
        span = abs(tops[-1] - tops[0])
        steps = [abs(y - x) for x, y in zip(tops, tops[1:])]
        glid = span < 2 or ontime(rec, "top", 2)
        check("a desk: posted from a sheet that held its top, Posted stands at the window's centre, as it always"
              " has, and gets there over frames, never in one",
              held and end[3] and centred and glid,
              f"held {held}, posted {end[3]}, top {round(end[0], 1)} for a centre of {round((end[2] - end[1]) / 2, 1)},"
              f" moved {round(span, 1)}, biggest frame {round(max(steps, default=0), 1)}")
        # ITS CARD FITS THE ROOM POSTED HAS (lib/postsheet.js fitCard): half the window, made smaller only where the
        # sheet is as tall as a centred sheet can be, 12px clear of the window's top and foot. Fitted under the held
        # top it came out smaller than its room, and Posted the form's own height.
        half = round(end[2] / 2)   # fitCard's room before it fits anything: half the window
        check("...and its card fits the room Posted has: kept at half the window, made smaller only where the sheet"
              " is as tall as a window lets it be", end[4] == f"{half}px" or abs(end[1] - (end[2] - 24)) < 1.5,
              f"card's room {end[4] or 'not set'} (half the window {half}px), the sheet {round(end[1], 1)} of {end[2] - 24}")
        check("posted: no page errors", not pg.__errs, "; ".join(pg.__errs[:2]))
        pg.close()

    # 5. UNDER REDUCE MOTION: at once, and the top still held.
    if part("reduced"):
        print("\nUNDER REDUCE MOTION")
        pg = sheet_open(b, "Pad", "desk", reduced=True)
        browsing.post_row(pg, "speed")
        rec = frames(pg, "#postSpeedPick", after=600)
        v, c = rec["v"], rec["click"] or 0
        after = [f["content"] for f in v if f["at"] > c]   # read after the tap: the tap's time is the reader's clock too
        anims = pg.evaluate("() => ['postSheet', 'postSpeedChips', 'postSpeedHint'].map(i => document.getElementById(i).getAnimations().length)")
        check("under Reduce Motion the speeds are there at once (no frame in between, no animation left), and the"
              " sheet's top and its pill still hold",
              bool(after) and len(set(after)) == 1 and after[0] > v[0]["content"] and anims == [0, 0, 0]
              and still(col(rec, "top")) and still(col(rec, "speed", 0)), f"{v[0]['content']} -> {sorted(set(after))} anims {anims}")
        pg.close()
    if part("again"):
        for ed in ("Pad", "Flip"):
            pg = sheet_open(b, ed, "phone")
            pg.set_viewport_size({"width": 402, "height": 600})      # (a small one, where the sheet is more than its room on both editors)
            waits.sized(pg, 402, 600)
            TOP = "() => { const s = document.getElementById('postSheet'); return [Math.round(s.scrollTop), s.scrollHeight > s.clientHeight + 40]; }"
            pg.evaluate("() => { const s = document.getElementById('postSheet'); s.scrollTop = 9999; }")
            down = pg.evaluate(TOP)
            pg.evaluate("() => document.querySelector('#postSheet .menu-handle').click()")
            pg.wait_for_function("() => document.getElementById('postOverlay').hidden")
            pg.evaluate("() => document.getElementById('postBtn').click()")
            pg.wait_for_selector("#postOverlay.open")
            pg.wait_for_timeout(500)
            again = pg.evaluate(TOP)
            check(f"{ed}, a phone: scrolled down, closed and opened again, it opens at its head, the picture in sight", down[0] > 20 and down[1] and again[0] == 0, str([down, again]))
            pg.close()

    b.close()

    # 6. THE SCROLLBAR'S ROOM: with the bars this Chromium draws when they are shown, as Windows draws them.
    if part("bar"):
        print("\nTHE SCROLLBAR HAS A ROOM OF ITS OWN")
        # Each row's room in from the sheet's edge on the left and on the right: centred, as every row stood before
        # any bar, the bar's room on the right is taken out of the sheet's own side room, not out of the rows.
        WHERE = r"""() => { const sh = document.getElementById('postSheet'), s = sh.getBoundingClientRect(), cs = getComputedStyle(sh);
          const q = sel => { const e = document.querySelector(sel); if (!e) return null; const r = e.getBoundingClientRect();
            return [Math.round((r.left - s.left) * 100) / 100, Math.round((s.right - r.right) * 100) / 100]; };
          return { rows: { wrap: q('#postWrapMode'), buttons: q('#postChoices'), title: q('#postTitleInput'), picture: q('#postSheet .post-preview'),
                           post: q('#postSubmitBtn') },
                   bar: parseFloat(cs.getPropertyValue('--post-bar')) || 0,
                   kept: sh.offsetWidth - sh.clientWidth - parseFloat(cs.borderLeftWidth) - parseFloat(cs.borderRightWidth),
                   fits: sh.scrollHeight <= sh.clientHeight }; }"""
        bb = p.chromium.launch(ignore_default_args=["--hide-scrollbars"])
        pg = sheet_open(bb, "Pad", "bars", "dark")
        rest = pg.evaluate(WHERE)
        recs = [frames(pg, "#postWrapMode button[data-mode=paper]"), frames(pg, "#postWrapMode button[data-mode=moment]")]
        widths = [w for r in recs for w in col(r, "wrap", 2)]
        cws = [w for r in recs for w in col(r, "cw")]
        # It fits at rest; the papers take it past its room (the bar comes); A moment brings it back (it goes).
        came = [rest["fits"], max(col(recs[0], "content")) > recs[0]["v"][0]["h"] + 1,
                recs[1]["v"][-1]["content"] <= recs[1]["v"][-1]["h"] + 1]
        pg.close()
        bb.close()
        check("where a bar takes room, the sheet measures it and keeps its room whether it shows or not (here "
              + str(rest["bar"]) + "px)", rest["bar"] > 0 and abs(rest["kept"] - rest["bar"]) < 0.5, str(rest))
        lop = {k: v for k, v in rest["rows"].items() if not v or abs(v[0] - v[1]) >= 0.5}
        check("...out of the sheet's own side room: at rest every row stands centred in the sheet, as with no bar"
              " (the pills, the title, the picture and Post)", not lop, str(lop or rest["rows"]))
        check("...and a bar that comes (Wrapping paper) or goes (A moment) moves nothing sideways: the rows'"
              " width the same on every frame", all(came) and still(widths) and len(set(cws)) == 1,
              f"came {came}, widths {sorted(set(widths))}, room {sorted(set(cws))}")

bad = [r for r in results if not r[0]]
print(f"\n{'=' * 62}\n{len(results) - len(bad)}/{len(results)} passed"
      + ("" if not bad else "  FAILURES: " + ", ".join(r[1] for r in bad)))
sys.exit(1 if bad else 0)
