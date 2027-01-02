"""Which styles are worked out again as a hand pulls across a drawing with the quiet line under it, how many elements each time, and what asked for it."""
import os, sys, json, collections; os.chdir(os.environ.get("TREE", "/home/user/quiet")); sys.path.insert(0, os.getcwd() + "/harness")
src = open("harness/verify_quietline.py").read().split("with sync_playwright() as pw:")[0].replace("__file__", "'harness/verify_quietline.py'")
exec(compile(src, "harness/verify_quietline.py", "exec"))
MOVE = "async ([q, x, y, w]) => { " + AT + " const F = []; let was = performance.now(); const cv = E.querySelector('.skribl-inline-canvas'), ev = (t, X) => cv.dispatchEvent(new PointerEvent(t, { bubbles: true, cancelable: true, pointerId: 4, pointerType: 'touch', isPrimary: true, button: 0, buttons: 1, clientX: X, clientY: y })); ev('pointerdown', x + w * .9); for (let k = 1; k <= 20; k++) { ev('pointermove', x + w * (.9 - .012 * k)); await new Promise(requestAnimationFrame); const n = performance.now(); F.push(Math.round(n - was)); was = n; } ev('pointerup', x + w * .6); return F; }"
with sync_playwright() as pw:
    b = pw.chromium.launch(); pid, _s = post("Loops, timed", lines=LOOPS("#8fd0b0"), size=TALL, ground="#123a5c", pace=70)
    for kind in ("quiet", "old"):
        s = See(b, owner, **OWNER_PHONE)
        if kind == "old": Held(s.pg, FILES, never=True)
        s.pg.goto(BASE + "/p/" + pid); c = Card(s, ".post-page > .post-art" if s.pg.locator(".post-page > .post-art").count() else ".post-page").there(); s.pg.wait_for_timeout(5000)
        cd = s.ctx.new_cdp_session(s.pg); cd.send("Emulation.setCPUThrottlingRate", {"rate": 6})
        HOW = os.environ.get("HOW", "play"); x, y, w, h = c.run("() => r(E)")
        if HOW == "play": c.run("() => { P.pause(); P.seek(8000); P.play(); }"); s.pg.wait_for_timeout(500)
        b.start_tracing(page=s.pg, categories=["devtools.timeline", "disabled-by-default-devtools.timeline.invalidationTracking", "disabled-by-default-devtools.timeline", "disabled-by-default-devtools.timeline.stack"])
        if HOW == "play": s.pg.wait_for_timeout(1000); f = []
        else: f = s.pg.evaluate(MOVE, [c.q, x, y + h * .4, w])
        ev = json.loads(b.stop_tracing())["traceEvents"]; json.dump(ev, open(f"/tmp/claude-0/s/687834978695/scratchpad/qh/trace_{kind}_{HOW}.json", "w"))
        up = [e for e in ev if e["name"] in ("UpdateLayoutTree", "RecalculateStyles")]; ly = [e for e in ev if e["name"] == "Layout"]
        print("==", kind, "frames", f, "| styles:", len(up), "times,", sum((e.get("args") or {}).get("elementCount", 0) for e in up), "elements,", round(sum(e.get("dur", 0) for e in up) / 1000), "ms | layouts:", len(ly), round(sum(e.get("dur", 0) for e in ly) / 1000), "ms")
        why = collections.Counter()
        for e in ev:
            if "nvalidation" in e["name"]:
                d = (e.get("args") or {}).get("data") or {}; why[(e["name"][:34], str(d.get("nodeName"))[:60], str(d.get("reason") or d.get("extraData") or "")[:50], str(d.get("changedClass") or d.get("changedAttribute") or d.get("changedPseudo") or d.get("invalidatedSelectorId") or "")[:40])] += 1
        for k, v in why.most_common(26): print(f"   {v:4d}  {' | '.join(k)}")
        s.close()
    b.close()
os._exit(0)
