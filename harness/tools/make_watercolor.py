#!/usr/bin/env python3
"""Paint How it works' Watercolor example through the real Pad, with a pen.

    SKRIBL_BASE=http://127.0.0.1:5001 python3 harness/tools/make_watercolor.py [--out DIR]

The plan is `art/watercolor-<name>.json`: the painting as a hand performs it, in
its order. Each line says when it starts (`at`, ms), its brush's size as laid, and
its pen's points [x, y, ms from the line's start, pressure]; a line of paint its
paints and its brush (`water`, as lib/watercolor.js keeps them: p, w, b, g, e), a
line of ink its colour; and the paper's moments ({"do": "done"}: Let it dry) are
where they fall. Nothing is pasted: the Pad's own brush is set to each line's paint,
its own buttons dry the paper, the pen goes in as Chrome's own pen input with its
pressure, and what is saved is what the Pad recorded, on its own clock.

A PLAN WITH A SONG (`song`: its file beside the examples, its beat) follows it: once
painted, the song goes into the Pad's own music drawer with Follow the music on, and
what is saved says where each line goes (`follow`), as a post of it would. The song
itself is not in the example: its card names it, and it is fetched when it is opened
(lib/helplearn.js). The jellyfish's is `art/jellyfish_tune.py`'s.

THE WATER KEEPS TIME WITH THE HAND, so the painting is only itself at its own pace:
the pen's moves are sent without waiting for each to be answered (a page busy with
its water answers late), and the run says how the time it took compares with the
plan's. Past a tenth over, it is not saved: run it again on a quiet machine.
"""
import argparse
import asyncio
import json
import os
import pathlib
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
BASE = os.environ.get("SKRIBL_BASE", "http://127.0.0.1:5001")
DEMOS = HERE.parents[1] / "skribl" / "static" / "help" / "demos"
# The Watercolor brush lays three times its number (lib/brushes.js PRESETS); a plan's sizes are as laid.
LAYS = 3
BRUSH = """(wc) => { const B = SkriblBrush; if (B.name() !== 'watercolor') B.setBrush('watercolor');
  B.setWater('paint', wc.p.length ? wc.p[0][0] : 'water'); B.setWater('mix', wc.p.length > 1 ? wc.p[1][0] : '');
  if (wc.p.length > 1) B.setWater('share', wc.p[1][1] * 100);
  for (const k of ['w', 'b', 'g', 'e']) B.setWater(k, wc[k]); }"""
PEN = "([c, s]) => { if (SkriblBrush.name() !== 'pen') SkriblBrush.setBrush('pen'); color = c; size = s; }"
PAPER = """([g, paper]) => { bgColor = g; canvasWrap.style.backgroundColor = g; bgGrain = paper; markGround(); layGrain();
  setTool('pen'); SkriblPressure.setEnabled(true); if (typeof smoothing !== 'undefined') smoothing = 0; }"""
SING = """([bpm, bar]) => { trimStart = 0; trimEnd = audioDuration; loopCrossfadeMs = 0; loopCutOnSilence = false; musicTempo = { bpm: bpm, phase: 0, bar: bar };
  musicFollow = { near: 100 }; updateTrimUI(); syncMusicDrawer(); }"""
SAVE = """() => { if (recording) endRecordingTake(); const p = serializeSkribl();
  for (const k of ['draftId', 'createdAt', 'updatedAt', 'title', 'userId']) delete p[k];
  delete p.music;
  for (const f of p.frames) { delete f.baseSnapshot; if (f.music) { delete f.music.data; delete f.music.name; } } return p; }"""


async def paint(plan):
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context(viewport={"width": 1280, "height": 960})
        page = await ctx.new_page()
        errs = []
        page.on("pageerror", lambda e: errs.append(str(e)))
        await page.goto(BASE + "/skribl-pad")
        await page.wait_for_timeout(900)
        await page.evaluate("""(label) => { window.SkriblHints && SkriblHints.hide(); const id = SkriblCanvasSizes.SIZES.find(s => s.label === label).id;
            document.querySelector(`#canvasSeg button[data-size='${id}']`).click(); }""", plan["canvas"])
        await page.wait_for_timeout(400)
        await page.evaluate(PAPER, [plan["ground"], plan["paper"]])
        await page.wait_for_timeout(300)
        lg = await page.evaluate("() => { const s = getCanvasLogicalSize(); return [s.width, s.height]; }")
        box = await page.locator("#canvas").bounding_box()
        sx, sy = box["width"] / lg[0], box["height"] / lg[1]
        cdp = await ctx.new_cdp_session(page)
        lines, sent, t0 = plan["lines"], [], time.perf_counter()
        start = lines[0]["at"]

        def now():
            return (time.perf_counter() - t0) * 1000 + start

        async def until(ms):
            while ms - now() > 0:
                left = ms - now()
                await asyncio.sleep((left - 1.2) / 1000 if left > 2 else 0)

        def pen(kind, x, y, force):
            sent.append(asyncio.ensure_future(cdp.send("Input.dispatchMouseEvent", {
                "type": kind, "x": box["x"] + x * sx, "y": box["y"] + y * sy, "button": "left", "pointerType": "pen",
                "buttons": 0 if kind == "mouseReleased" else 1, "clickCount": 0 if kind == "mouseMoved" else 1, "force": force})))

        for l in lines:
            if sent:                       # the last line is all in before the brush changes
                await asyncio.gather(*sent)
                sent.clear()
            if "water" in l:
                await page.evaluate(BRUSH, l["water"])
                await page.evaluate("(s) => { size = s; }", l["size"] / LAYS)
            elif "ink" in l:
                await page.evaluate(PEN, [l["ink"], l["size"]])
            t0 += max(0, now() - l["at"]) / 1000      # late for one line is late for all: the pauses keep their length
            await until(l["at"])
            if "do" in l:
                await page.evaluate("(id) => document.getElementById(id).click()", {"wet": "wcWet", "dry": "wcDry", "done": "wcLetDry"}[l["do"]])
                continue
            for k, (x, y, ms, force) in enumerate(l["pts"]):
                await until(l["at"] + ms)
                pen("mouseMoved" if k else "mousePressed", x, y, max(0.001, min(1, force)))
            pen("mouseReleased", x, y, 0)
        await asyncio.gather(*sent)
        await page.wait_for_timeout(300)
        if plan.get("song"):
            await page.evaluate("() => { if (recording) endRecordingTake(); }")
            await page.set_input_files("#musicInput", str(DEMOS / plan["song"]["file"]))
            await page.wait_for_function("() => !!currentAudioBuffer && audioDuration > 0")
            await page.wait_for_timeout(1500)      # heard: its own beat goes over what the ears made of it
            await page.evaluate(SING, [plan["song"]["bpm"], plan["song"]["bar"]])
        doc = await page.evaluate(SAVE)
        await b.close()
        return doc, errs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--plan", default="watercolor-bird")
    ap.add_argument("--out", default=str(DEMOS))
    args = ap.parse_args()
    plan = json.loads((HERE / "art" / (args.plan + ".json")).read_text())
    doc, errs = asyncio.run(paint(plan))
    f = doc["frames"][0]
    took, want = f["strokes"][-1]["t"] / 1000, plan["seconds"]
    print(f"{plan['name']}: {len(f['strokeGroups'])} lines, {len(f['strokes'])} points, {took:.1f} s (planned {want})")
    if errs:
        sys.exit(f"page errors: {errs[:2]}")
    if took > want * 1.1:
        sys.exit("slower than its plan by more than a tenth: the water ran on. Not saved; run it again on a quiet machine.")
    path = pathlib.Path(args.out) / (plan["name"] + ".json")
    path.write_text(json.dumps(doc, separators=(",", ":")))
    print(f"saved {path} ({path.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
