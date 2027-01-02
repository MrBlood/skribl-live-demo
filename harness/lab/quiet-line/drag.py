"""What the first moment of a pull across a drawing costs with the quiet line under it: the browser's own trace, a processor slowed six times."""
import os, sys, json; os.chdir("/home/user/quiet"); sys.path.insert(0, "/home/user/quiet/harness")
src = open("harness/verify_quietline.py").read().split("with sync_playwright() as pw:")[0].replace("__file__", "'harness/verify_quietline.py'")
exec(compile(src, "harness/verify_quietline.py", "exec"))
with sync_playwright() as pw:
    b = pw.chromium.launch(); pid, _s = post("Loops, timed", lines=LOOPS("#8fd0b0"), size=TALL, ground="#123a5c", pace=70)
    for kind in ("quiet", "old"):
        s = See(b, owner, **OWNER_PHONE)
        if kind == "old": Held(s.pg, FILES, never=True)
        s.pg.goto(BASE + "/p/" + pid); c = Card(s, ".post-page > .post-art" if s.pg.locator(".post-page > .post-art").count() else ".post-page").there(); s.pg.wait_for_timeout(6500)
        cd = s.ctx.new_cdp_session(s.pg); cd.send("Emulation.setCPUThrottlingRate", {"rate": 6}); cd.send("Profiler.enable"); cd.send("Profiler.setSamplingInterval", {"interval": 200}); cd.send("Performance.enable")
        m = lambda: {v["name"]: v["value"] for v in cd.send("Performance.getMetrics")["metrics"]}
        x, y, w, h = c.run("() => r(E)"); a = m(); cd.send("Profiler.start")
        f = s.pg.evaluate("async ([q, x, y, w]) => { " + AT + " const F = []; let was = performance.now(); const cv = E.querySelector('.skribl-inline-canvas'), ev = (t, X) => cv.dispatchEvent(new PointerEvent(t, { bubbles: true, cancelable: true, pointerId: 4, pointerType: 'touch', isPrimary: true, button: 0, buttons: 1, clientX: X, clientY: y })); ev('pointerdown', x + w * .9); for (let k = 1; k <= 6; k++) { ev('pointermove', x + w * (.9 - .012 * k)); await new Promise(requestAnimationFrame); const n = performance.now(); F.push(Math.round(n - was)); was = n; } return F; }", [c.q, x, y + h * .4, w])
        pr = cd.send("Profiler.stop")["profile"]; z = m(); own = {}; nodes = {n["id"]: n for n in pr["nodes"]}; par = {}
        for n in pr["nodes"]:
            for k in n.get("children", []): par[k] = n["id"]
        for sid, dt in zip(pr["samples"], pr["timeDeltas"]):
            n = nodes[sid]; names = set(); q = sid
            while q: k = nodes[q]["callFrame"]; names.add((k["functionName"] or "(anon)") + " " + k["url"].split("/")[-1].split("?")[0] + ":" + str(k["lineNumber"] + 1)); q = par.get(q)
            for k in names: own[k] = own.get(k, 0) + dt / 1000
        print(kind, "frames", f, {k: round(1000 * (z[k] - a[k]), 1) for k in ("ScriptDuration", "RecalcStyleDuration", "LayoutDuration", "TaskDuration")}, "recalcs", z["RecalcStyleCount"] - a["RecalcStyleCount"], "layouts", z["LayoutCount"] - a["LayoutCount"])
        for k, v in sorted(own.items(), key=lambda q: -q[1])[:22]: print(f"   {v:7.1f} ms  {k}")
        s.close()
    b.close()
os._exit(0)
