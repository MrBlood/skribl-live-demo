"""Plays, once or on a loop: the artist's pick (the owner's "All yes", Dec 20;
DECISIONS.md, "Loop as your pick, built").

The owner, of a drawing already posted: "I forgot to turn loop on and edit
doesn't let me. Should it?" So the Post sheet, which both editors share and
which Edit post opens too, asks under "Viewers start at": Plays, Once or On a
loop. Once is the default, as every drawing has played since Nov 15. On a
loop rides in the payload as `playLoop: true`, and every player that plays
the drawing in place starts with its loop pressed, the viewer free to stop
it. A Flip whose pages already loop forever loops whatever the pick says, so
its sheet says so instead of asking.

WHAT IS ASKED, AND HOW IT IS READ
  * The server's answer to each value, and what a stored post keeps.
  * A draw-back's drawing is composed on the server from the answer: it keeps
    the answer's pick (social/drawback.py, in-process).
  * The sheet is read as painted: the row's words, which choice is lit
    (aria-pressed, written by lib/segslider.js from the class), and the line
    under it; the pick from what each editor writes (serializeSkribl,
    serializeFlip, the autosave) and from the request a post sends.
  * The players are read by playing: a drawing on a loop is still playing
    after its end and never says it ended; one played once says so.
"""
import gzip
import json
import math
import os
import sys
import urllib.error
import urllib.request

from assertions import make_check
import browsing

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    print("SKIP: playwright is not installed")
    sys.exit(0)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = os.environ.get("SKRIBL_BASE", "http://127.0.0.1:5001")
results = []
check = make_check(results, with_detail=True)

PAD_ONCE = "Plays once, then rests on the finished drawing."
PAD_LOOP = "Draws itself again, until somebody stops it."
FLIP_ONCE = "Plays once, then rests on its last page."
FLIP_LOOP = "Plays again from page 1, until somebody stops it."
FOREVER = "Forever, because of the Loop on its pages. Anyone watching can stop it."


def drawing(n=24, step=20, extra=None):
    """A short Pad payload: one stroke of `n` points `step` ms apart."""
    pts = [{"x": 100 + i * 12, "y": 220 + math.sin(i / 3) * 30, "color": "#7c5cff", "size": 6,
            "t": i * step, "start": i == 0} for i in range(n)]
    p = {"version": 2, "schemaVersion": 2, "playbackMode": "replay", "pauseMode": "tight", "fps": None,
         "canvasSize": {"cssWidth": 816, "cssHeight": 612},
         "frames": [{"strokes": pts, "strokeGroups": [n], "background": {"color": "#f6f2ea"}}], "title": "plays"}
    p.update(extra or {})
    return p


def post(payload):
    req = urllib.request.Request(BASE + "/api/skribls", data=json.dumps(payload).encode(),
                                 headers={"Content-Type": "application/json"})
    try:
        r = urllib.request.urlopen(req, timeout=20)
        return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read() or b"{}")


def body_of(req):
    """A post's request body as JSON: the editors send it gzipped (lib/gzipbody.js)."""
    raw = req.post_data_buffer or b""
    if raw[:2] == b"\x1f\x8b":
        raw = gzip.decompress(raw)
    return json.loads(raw or b"{}")


def stored(pid):
    with urllib.request.urlopen(BASE + "/api/skribls/" + pid, timeout=20) as r:
        return json.loads(r.read())["skribl"]


# The row as a person sees it: its words, the lit choice, the line under it,
# and whether the switch is painted (a rect is not a paint).
ROW = """() => { const r = document.getElementById('postPlays'); if (!r) return null;
  const seg = document.getElementById('postPlaysSeg'), sr = seg.getBoundingClientRect();
  const hit = sr.width ? document.elementFromPoint(sr.left + sr.width / 2, sr.top + sr.height / 2) : null;
  const sp = document.querySelector('#postSheet .post-speed');
  return { label: r.querySelector('.post-field-label').textContent.trim(),
           buttons: [...seg.querySelectorAll('button')].map(b => b.textContent.trim() + (b.getAttribute('aria-pressed') === 'true' ? '*' : '')),
           line: document.getElementById('postPlaysHint').textContent,
           painted: !!hit && seg.contains(hit), tall: Math.round(sr.height),
           afterSpeed: sp ? document.getElementById('postChoice-speed').nextElementSibling === document.getElementById('postChoice-plays') : null }; }"""


def draw_on_pad(pg):
    box = pg.locator("#canvas").bounding_box()
    pg.mouse.move(box["x"] + 60, box["y"] + 200)
    pg.mouse.down()
    for i in range(40):
        pg.mouse.move(box["x"] + 60 + i * 5, box["y"] + 200 + math.sin(i / 6) * 30)
    pg.mouse.up()
    pg.wait_for_timeout(200)
    pg.evaluate("() => { if (recording) endRecordingTake(); }")


def open_sheet(pg):
    pg.click("#postBtn")
    pg.wait_for_timeout(700)
    # Never waits on a row that is not there: a missing row is a red row, not a stop.
    if pg.evaluate("() => !!document.getElementById('postPlays')"):
        browsing.post_row(pg, "plays")
    pg.wait_for_timeout(150)


def tap(pg, which):
    pg.evaluate("(w) => document.querySelector('#postPlaysSeg button[data-plays=\"' + w + '\"]')?.click()", which)
    pg.wait_for_timeout(500)


FLIP_PAGES = """() => { if (window.SkriblHints) SkriblHints.hide();
  const pt = (x, i) => ({ x: x + i * 6, y: 200 + (i % 5) * 5, size: 6, color: '#7c5cff', t: i * 20, start: i === 0 });
  frames.length = 0;
  for (let k = 0; k < 4; k++) frames.push({ strokes: Array.from({ length: 14 }, (_, i) => pt(100 + k * 40, i)), strokeGroups: [14] });
  fps = 12; idx = 0; buildStrip(); render(); }"""


with sync_playwright() as p:
    b = p.chromium.launch()

    # ---- 1. THE SERVER --------------------------------------------------------
    print("\n1 — THE SERVER: true, or left out")
    codes = {repr(v): post(drawing(extra={} if v == "absent" else {"playLoop": v}))
             for v in ("absent", True, False, 1, 0, "yes", None)}
    check("a post may carry playLoop true, or none at all (null is none)",
          all(codes[k][0] == 201 for k in ("'absent'", "True", "None")), str({k: v[0] for k, v in codes.items()}))
    check("...and anything else is refused, in words that say what it may be: false, 1, 0, \"yes\"",
          all(codes[k][0] == 400 and codes[k][1].get("error") == "'playLoop' must be true, or left out."
              for k in ("False", "1", "0", "'yes'")), str({k: v for k, v in codes.items() if v[0] != 201}))
    on, off = stored(codes["True"][1]["id"]), stored(codes["'absent'"][1]["id"])
    check("a post on a loop keeps playLoop: true, and one left out keeps no such key",
          on.get("playLoop") is True and "playLoop" not in off, f"{on.get('playLoop')!r} / {'playLoop' in off}")

    # ---- 2. A DRAW-BACK ------------------------------------------------------
    print("\n2 — A DRAW-BACK keeps the answer's pick (social/drawback.py)")
    sys.path.insert(0, ROOT)
    from social import drawback as DB
    hers, his = drawing(), drawing(extra={"playLoop": True})
    flip_hers = dict(drawing(), playbackMode="flip", fps=12)
    made = {"own": DB.own(hers, his), "join": DB.join(hers, his),
            "paged": DB._paged(flip_hers, his, [])}
    check("the answer On a loop: its drawing plays on a loop, whichever way it is composed (one hand, two, a Flip's pages)",
          all(m.get("playLoop") is True for m in made.values()), str({k: m.get("playLoop") for k, m in made.items()}))
    plain = {"own": DB.own(hers, drawing()), "join": DB.join(hers, drawing()), "paged": DB._paged(flip_hers, drawing(), [])}
    check("...and an answer that plays once carries no such key, nor takes hers",
          all("playLoop" not in m for m in plain.values())
          and "playLoop" not in DB.join(drawing(extra={"playLoop": True}), drawing()), str({k: "playLoop" in m for k, m in plain.items()}))

    # ---- 3. THE PAD'S POST SHEET ----------------------------------------------
    for label, vw, vh in (("phone", 402, 874), ("desk", 1280, 800)):
        print(f"\n3 — THE PAD'S POST SHEET ({label})")
        ctx = b.new_context(viewport={"width": vw, "height": vh})
        pg = ctx.new_page()
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        browsing.goto(pg, BASE, "/skribl-pad")
        draw_on_pad(pg)
        open_sheet(pg)
        row = pg.evaluate(ROW)
        check(f"[{label}] after Speed, a button of its own, and its row: Plays, Once (lit) or On a loop, painted, a 44px tap,"
              " and the line says what Once does",
              row and row["label"] == "Plays" and row["buttons"] == ["Once*", "On a loop"] and row["painted"]
              and row["tall"] >= 44 and row["afterSpeed"] is True and row["line"] == PAD_ONCE, str(row))
        check(f"[{label}] ...untouched, the drawing carries no loop: Once is what every drawing already is",
              pg.evaluate("() => !('playLoop' in serializeSkribl()) && !('playLoop' in JSON.parse(JSON.stringify(serializeAutosave())))"))
        tap(pg, "loop")
        row = pg.evaluate(ROW) or {}
        got = pg.evaluate("() => [serializeSkribl().playLoop, JSON.parse(JSON.stringify(serializeAutosave())).playLoop]")
        check(f"[{label}] On a loop: lit, the line says it draws itself again until somebody stops it, and the drawing"
              " carries playLoop: true (what it posts, and its autosave)",
              row.get("buttons") == ["Once", "On a loop*"] and row.get("line") == PAD_LOOP and got == [True, True], f"{row} {got}")
        tap(pg, "once")
        check(f"[{label}] ...and Once again takes it away", pg.evaluate("() => !('playLoop' in serializeSkribl())")
              and (pg.evaluate(ROW) or {}).get("line") == PAD_ONCE)
        if label == "phone":
            tap(pg, "loop")
            sent = []
            pg.on("request", lambda r: sent.append(r) if r.method == "POST" and r.url.endswith("/api/skribls") else None)
            with pg.expect_response(lambda r: r.request.method == "POST" and r.url.endswith("/api/skribls")) as resp:
                pg.click("#postSubmitBtn")
            res = resp.value
            body = body_of(sent[0]) if sent else {}
            pid = (res.json() or {}).get("id") if res.status == 201 else None
            check("Post sends the pick, and the post keeps it: playLoop true where it is stored",
                  body.get("playLoop") is True and res.status == 201 and pid and stored(pid).get("playLoop") is True,
                  f"sent {body.get('playLoop')!r}, {res.status}, stored {pid and stored(pid).get('playLoop')!r}")
            pg.wait_for_timeout(400)
            # THE AUTOSAVE: the page again, the drawing and its pick with it.
            pg.evaluate("() => { if (typeof saveNow === 'function') saveNow(); }")
            pg.wait_for_timeout(600)
            browsing.goto(pg, BASE, "/skribl-pad")
            pg.wait_for_timeout(600)
            open_sheet(pg)
            check("the page again (its autosave): the sheet says On a loop, as it was left",
                  (pg.evaluate(ROW) or {}).get("buttons") == ["Once", "On a loop*"], str(pg.evaluate(ROW)))
            # NEW SKRIBL: a new drawing plays once; Undo brings the pick back with the drawing.
            pg.keyboard.press("Escape")
            pg.wait_for_timeout(400)
            pg.evaluate("() => clearAllWithUndo()")
            pg.wait_for_timeout(300)
            new = pg.evaluate("() => authorLoop")
            pg.evaluate("() => window.SkriblNewUndo && document.querySelector('.toast button, #toast button')?.click()")
            pg.wait_for_timeout(500)
            back = pg.evaluate("() => authorLoop")
            check("New Skribl: a new drawing plays once; its Undo brings the old one back On a loop",
                  new is False and back is True, f"new {new!r}, after Undo {back!r}")
            # EDIT POST: the Pad opens a post through loadSkribl, its pick with it.
            pg.evaluate("(d) => loadSkribl(d)", drawing(extra={"playLoop": True}))
            pg.wait_for_timeout(500)
            open_sheet(pg)
            a = (pg.evaluate(ROW) or {}).get("buttons")
            pg.keyboard.press("Escape")
            pg.wait_for_timeout(400)
            pg.evaluate("(d) => loadSkribl(d)", drawing())
            pg.wait_for_timeout(500)
            open_sheet(pg)
            z = (pg.evaluate(ROW) or {}).get("buttons")
            check("a posted drawing opened again (Edit post's way in): On a loop if it was, Once if not",
                  a == ["Once", "On a loop*"] and z == ["Once*", "On a loop"], f"{a} / {z}")
        check(f"[{label}] no page error", not errs, "; ".join(errs)[:200])
        ctx.close()

    # ---- 4. FLIP'S POST SHEET -------------------------------------------------
    print("\n4 — FLIP'S POST SHEET")
    ctx = b.new_context(viewport={"width": 402, "height": 874})
    pg = ctx.new_page()
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    browsing.goto(pg, BASE, "/flip")
    pg.evaluate(FLIP_PAGES)
    open_sheet(pg)
    row = pg.evaluate(ROW)
    check("Flip asks it too, in its own words: Plays, Once (lit) or On a loop, and Once rests on its last page",
          row and row["buttons"] == ["Once*", "On a loop"] and row["painted"] and row["line"] == FLIP_ONCE
          and row["afterSpeed"] is None, str(row))
    tap(pg, "loop")
    row = pg.evaluate(ROW) or {}
    got = pg.evaluate("() => [serializeFlip().playLoop]")
    check("...On a loop plays again from page 1, and the animation carries playLoop: true (its autosave and drafts too)",
          row.get("buttons") == ["Once", "On a loop*"] and row.get("line") == FLIP_LOOP and got == [True], f"{row} {got}")
    sent = []
    pg.on("request", lambda r: sent.append(r) if r.method == "POST" and r.url.endswith("/api/skribls") else None)
    with pg.expect_response(lambda r: r.request.method == "POST" and r.url.endswith("/api/skribls")) as resp:
        pg.click("#postSubmitBtn")
    res = resp.value
    body = body_of(sent[0]) if sent else {}
    pid = (res.json() or {}).get("id") if res.status == 201 else None
    check("...and Post sends it, and the post keeps it", body.get("playLoop") is True and pid
          and stored(pid).get("playLoop") is True, f"sent {body.get('playLoop')!r}, {res.status}")
    pg.wait_for_timeout(400)
    pg.keyboard.press("Escape")
    pg.wait_for_timeout(400)
    # A FOREVER STRETCH loops whatever the pick says: the switch steps aside.
    pg.evaluate("() => { docLoop = { from: 1, to: 2, forever: true }; }")
    open_sheet(pg)
    row = pg.evaluate(ROW) or {}
    check("a Flip whose pages loop forever asks nothing: the switch is not painted, and the line says why",
          row.get("painted") is False and row.get("tall") == 0 and row.get("line") == FOREVER, str(row))
    pg.keyboard.press("Escape")
    pg.wait_for_timeout(400)
    pg.evaluate("() => { docLoop = null; }")
    pg.evaluate("() => newSkriblWithUndo()")
    pg.wait_for_timeout(300)
    new = pg.evaluate("() => docPlaysLoop")
    pg.evaluate("() => restoreClear()")
    back = pg.evaluate("() => docPlaysLoop")
    check("New Skribl: a new animation plays once; its Undo brings the old one back On a loop",
          new is False and back is True, f"new {new!r}, after Undo {back!r}")
    check("no page error (Flip)", not errs, "; ".join(errs)[:200])
    ctx.close()

    # ---- 5. THE PLAYERS --------------------------------------------------------
    print("\n5 — THE PLAYERS: on a loop from the start, and anyone watching can stop it")
    pg = b.new_page(viewport={"width": 900, "height": 900})
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    browsing.goto(pg, BASE, "/feed")
    # A short drawing (about half a second), played at 1x: its end comes quickly.
    st = pg.evaluate("""async ([looped, once]) => {
        // Each in view, side by side: a player scrolled out of view is paused for it (the observer).
        let at = 0;
        const make = (p) => { const src = document.querySelector('.skribl-inline'); const el = src.cloneNode(true);
          el.style.cssText = 'position:fixed;top:0;left:' + (at++ * 300) + 'px;width:290px;height:290px;z-index:9999';
          document.body.appendChild(el); const pl = window.SkriblInline.attach(el, p); return [el, pl]; };
        const [e1, p1] = make(looped), [e2, p2] = make(once);
        const ended = new Set();
        e1.addEventListener('skribl:ended', () => ended.add(1)); e2.addEventListener('skribl:ended', () => ended.add(2));
        const btn = (el) => el.querySelector('.skribl-inline-loop');
        const start = [p1.looping(), btn(e1) && btn(e1).getAttribute('aria-pressed'), p2.looping(), btn(e2) && btn(e2).getAttribute('aria-pressed')];
        // One at a time: a player that starts settles any other that plays.
        p1.play();
        await new Promise(r => setTimeout(r, 2200));
        const loopState = p1.state().state;
        p1.pause();
        p2.play();
        await new Promise(r => setTimeout(r, 2200));
        const after = [loopState, p2.state().state, [...ended]];
        // The viewer stops it: their ⟲, then the same drawing adopted again (a swap back) keeps their word.
        btn(e1).click();
        p1.adopt(looped);
        const stopped = [p1.looping(), btn(e1).getAttribute('aria-pressed')];
        // A host that plays a card once says so, and the payload's pick does not overrule it.
        const [e3, p3] = make(once); p3.setLoop(false); p3.adopt(looped);
        return { start, after, stopped, host: p3.looping() }; }""", [drawing(extra={"playLoop": True}), drawing()])
    check("a post's player: On a loop starts with its ⟲ pressed (Repeating); one that plays once, unpressed",
          st["start"] == [True, "true", False, "false"], str(st["start"]))
    check("...played past its end, the loop is still playing and never says it ended; the other ended and said so",
          st["after"][0] == "playing" and st["after"][1] != "playing" and st["after"][2] == [2], str(st["after"]))
    check("...the viewer's ⟲ stops it, and their word stands when the drawing comes round again (adopted again)",
          st["stopped"] == [False, "false"], str(st["stopped"]))
    check("...and a page that plays a card once (Home's hello, a face) keeps it once, whatever the drawing says",
          st["host"] is False, str(st["host"]))
    check("no page error (the players)", not errs, "; ".join(errs)[:200])
    pg.close()

    # THE LINK PAGE (/s/<id>): its own loop button, lit from the start for a post on a loop.
    looped_id = post(drawing(extra={"playLoop": True}))[1]["id"]
    once_id = post(drawing())[1]["id"]
    out = {}
    for name, pid in (("loop", looped_id), ("once", once_id)):
        pg = b.new_page(viewport={"width": 900, "height": 900})
        browsing.goto(pg, BASE, "/s/" + pid)
        pg.wait_for_timeout(500)
        pressed = pg.get_attribute("#playerLoopBtn", "aria-pressed")
        pg.click("#playerPlayBtn")
        pg.wait_for_timeout(2200)
        out[name] = [pressed, pg.get_attribute("#playerPlayBtn", "aria-label")]
        if name == "loop":
            pg.click("#playerLoopBtn")
            out["stop"] = pg.get_attribute("#playerLoopBtn", "aria-pressed")
        pg.close()
    check("its link page: a post on a loop starts with Loop lit and is still playing past its end; one that plays once"
          " starts unlit and has stopped",
          out["loop"] == ["true", "Pause"] and out["once"] == ["false", "Play"], str(out))
    check("...and its Loop button still stops it", out.get("stop") == "false", str(out.get("stop")))

    b.close()

print("\n" + "=" * 62)
passed = sum(1 for r in results if r[0])
print(f"{passed}/{len(results)} passed" + ("" if passed == len(results) else
      "  FAILURES: " + ", ".join(r[1] for r in results if not r[0])))
sys.exit(0 if passed == len(results) else 1)
