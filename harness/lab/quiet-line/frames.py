"""How long the frames are as a drawing plays, with the quiet line under it and with the line there was (its files held back for ever), in the engine named by
QUIETLINE_ENGINE. Run from a checkout of the branch that has harness/verify_quietline.py, whose own server, post and hands it borrows: python frames.py."""
import os, sys, statistics as st
sys.path.insert(0, os.path.join(os.getcwd(), "harness"))
src = open("harness/verify_quietline.py").read().split("with sync_playwright() as pw:")[0].replace("__file__", "'harness/verify_quietline.py'")
exec(compile(src, "harness/verify_quietline.py", "exec"))
REC = "() => { window.FR = []; let was = 0, go = true; window.STOP = () => { go = false; return FR.slice(); }; const f = (t) => { if (was) FR.push(Math.round(t - was)); was = t; if (go) requestAnimationFrame(f); }; requestAnimationFrame(f); }"
with sync_playwright() as pw:
    b = getattr(pw, os.environ.get("QUIETLINE_ENGINE", "chromium")).launch()
    pid, _s = post("Loops, timed", lines=LOOPS("#8fd0b0"), size=TALL, ground="#123a5c", pace=70)
    for n in range(-1, 4):      # (-1: the browser's own first page, which pays for everybody; then either of the two first, turn about)
        for kind in (("quiet",) if n < 0 else ("quiet", "old") if n % 2 == 0 else ("old", "quiet")):
            s = See(b, owner, **OWNER_PHONE)
            if kind == "old":
                Held(s.pg, FILES, never=True)
            s.pg.goto(BASE + "/p/" + pid)
            c = Card(s, ".post-page > .post-art" if s.pg.locator(".post-page > .post-art").count() else ".post-page").there()
            s.pg.wait_for_timeout(6500)
            worn = c.run("() => [L.classList.contains('is-quiet'), L.classList.contains('is-plain')]")
            out = []
            for what, js in (("played from 10.5 s", "() => { P.pause(); P.seek(10500); P.play(); }"), ("and on", "() => {}")):
                s.pg.evaluate(REC); c.run(js); s.pg.wait_for_timeout(2500); f = s.pg.evaluate("() => STOP()"); out.append((what, len(f), max(f), round(st.median(f)), sorted(f)[int(len(f) * .95)], sum(f)))
            s.pg.evaluate(REC)
            x, y, w, h = c.run("() => r(E)")
            s.pg.evaluate("async ([q, x, y, w]) => { " + AT + " const cv = E.querySelector('.skribl-inline-canvas'), ev = (t, X) => cv.dispatchEvent(new PointerEvent(t, { bubbles: true, cancelable: true, pointerId: 4, pointerType: 'touch', isPrimary: true, button: 0, buttons: 1, clientX: X, clientY: y })); ev('pointerdown', x + w * .9); for (let k = 1; k <= 60; k++) { ev('pointermove', x + w * (.9 - .012 * k)); await new Promise(requestAnimationFrame); } ev('pointerup', x + w * .18); }", [c.q, x, y + h * .4, w])
            f = s.pg.evaluate("() => STOP()"); out.append(("pulled across (its first eight frames " + " ".join(map(str, f[:8])) + ")", len(f), max(f), round(st.median(f)), sorted(f)[int(len(f) * .95)], sum(f)))
            print(n, kind, worn, " | ".join(f"{a}: {b_} frames, longest {c_}, middle {d}, one in twenty over {e}" for a, b_, c_, d, e, _t in out), flush=True)
            s.close()
    b.close()
os._exit(0)
