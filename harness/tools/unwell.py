#!/usr/bin/env python3
"""A suite, untouched, with one thing done to the browser it drives: how a red that came once, on a slow machine, is made to happen here.

    python3 harness/tools/unwell.py --latency 700 --kb 300 harness/verify_studio2.py
    python3 harness/tools/unwell.py --fades 0.7 harness/verify_flower.py

  --latency MS   every answer comes that much later, and --kb KB a second of it (400, unsaid)
  --cpu N        the page's processor N times slower
  --fades R      every fade and glide at R of its pace (0.7: a fifth of a second lasts 0.29)
  --stall MS     the page stops for about MS at a time, over and over
  --graph MS     the page is joining and letting go of sound nodes for MS of every ten or so, in every sound it has
  --glide MS     a glide the page is asked to make (a smooth scroll) begins that much later, its frames going on meanwhile
  --behind MS    what the last tab opened keeps (localStorage) the ones before it hear of that much later: each has a copy of its own, and it is a moment behind

ONE AT A TIME, so what makes it red says what it was; and the mended check is asked the same again (WORKING-AGREEMENTS.md, "A GUESS AT A RED IS MADE TO
HAPPEN BEFORE ITS MEND"). The suite's own variables (its _ONLY or _PART, SKRIBL_BASE) go before the command, as ever. Where a wait runs out it says what was
waited for, and where. Chromium only. A SUITE THAT TURNS THE SIGNAL OFF (set_offline) is not asked with --latency: the two are one setting of the browser's.

WHY (Dec 31). Two reds of one morning came once each on GitHub's machines. Everybody's first guess, a slow processor, was wrong for both: at twenty-two times
slower neither came. One was the network (a Pad drawn on before the pen's own file had come), the other a fade (a drawer read a hair before it was whole), and
each came the first time its own thing was done. And --graph, that evening: three takes of a fade that was right, each called a recording with two holes in it. Busy
processors did nothing; a page at its sound's wiring holds the browser's frame clock back a block, which the recorder had taken for sound it never heard.
And --glide (Jan 1): a page "still for twelve frames" that had not set out yet, twice in one day, each called something else first. Neither --stall nor --cpu brought it: they
hold the frames back as well.
And --behind (Jan 2): an older tab, closed in the instant the other had saved, kept its own drawing as the newest. Once in fifteen on GitHub's machines, never
here, and nothing above brought it.
"""
import argparse
import os
import runpy
import sys
from pathlib import Path


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    for name in ("latency", "cpu", "fades", "stall", "graph", "glide", "behind"):
        ap.add_argument("--" + name, type=float)
    ap.add_argument("--kb", type=float, default=400)
    ap.add_argument("suite")
    a = ap.parse_args()
    suite = Path(a.suite).resolve()
    root = suite.parents[1]
    sys.path[:0] = [str(root), str(root / "harness"), str(root / "harness" / "tools")]
    os.chdir(root)
    from playwright.sync_api import BrowserContext, Page, TimeoutError as RanOut
    new_page = BrowserContext.new_page

    def page_of(ctx):
        page = new_page(ctx)
        say = ctx.new_cdp_session(page).send
        if a.latency:
            say("Network.enable")
            say("Network.emulateNetworkConditions", {"offline": False, "latency": a.latency, "downloadThroughput": a.kb * 1024, "uploadThroughput": a.kb * 1024})
        if a.cpu:
            say("Emulation.setCPUThrottlingRate", {"rate": a.cpu})
        if a.fades:
            say("Animation.enable")
            say("Animation.setPlaybackRate", {"playbackRate": a.fades})
        if a.stall:
            page.add_init_script("(() => { const go = () => { const t = performance.now(), n = %g * (0.4 + Math.random() * 1.2); while (performance.now() - t < n); setTimeout(go, n * (0.3 + Math.random() * 0.7)); }; setTimeout(go, 800); })();" % a.stall)
        if a.graph:
            page.add_init_script("""(() => { const Was = window.AudioContext; if (!Was) return;
  const At = function (...x) { const c = new Was(...x), z = c.createGain();
    (function go() { if (c.state === 'closed') return; const till = performance.now() + %g; while (performance.now() < till) { const g = c.createGain(); g.connect(z); g.disconnect(); } setTimeout(go, 6); })();
    return c; }; At.prototype = Was.prototype; window.AudioContext = At; if (window.webkitAudioContext) window.webkitAudioContext = At; })();""" % a.graph)
        if a.glide:
            page.add_init_script("for (const [on, n] of [[window, 'scrollTo'], [window, 'scrollBy'], [Element.prototype, 'scrollIntoView']]) { const was = on[n]; on[n] = function (...x) { const go = () => was.apply(this, x);"
                                 " return x[0] && x[0].behavior === 'smooth' ? void setTimeout(go, %g) : go(); }; }" % a.glide)
        if a.behind:
            page.add_init_script("""(() => { const P = Storage.prototype, get = P.getItem, set = P.setItem, rem = P.removeItem, seen = new Map(), me = String(Math.random());
  set.call(localStorage, 'unwell:last', me); const late = () => get.call(localStorage, 'unwell:last') !== me;
  const mine = (s, k, v) => { if (s === localStorage) seen.set(String(k), { v: v, at: 0 }); };
  P.setItem = function (k, v) { set.call(this, k, v); mine(this, k, String(v)); };
  P.removeItem = function (k) { rem.call(this, k); mine(this, k, null); };
  addEventListener('storage', (e) => { if (e.late || e.storageArea !== localStorage || !late()) return; e.stopImmediatePropagation();
    const s = seen.get(String(e.key)), l = new StorageEvent('storage', { key: e.key, oldValue: e.oldValue, newValue: e.newValue, url: e.url, storageArea: e.storageArea });
    if (s && !s.at) s.at = performance.now(); l.late = true; setTimeout(() => dispatchEvent(l), %g); }, true);
  P.getItem = function (k) { const v = get.call(this, k); if (this !== localStorage) return v;
    const s = seen.get(String(k)), now = performance.now();
    if (!s) { seen.set(String(k), { v: v, at: 0 }); return v; }
    if (v === s.v || !late()) { s.v = v; s.at = 0; return v; }
    if (!s.at) s.at = now;
    if (now - s.at < %g) return s.v;
    s.v = v; s.at = 0; return v; }; })();""" % (a.behind, a.behind))
        return page

    def told(name):
        wait = getattr(Page, name)

        def waited(page, what, *args, **kw):
            try:
                return wait(page, what, *args, **kw)
            except RanOut:
                print(f"  [RAN OUT] {name} on {page.url}: {' '.join(str(what).split())[:220]}", flush=True)
                raise
        setattr(Page, name, waited)

    BrowserContext.new_page = page_of
    for name in ("wait_for_function", "wait_for_selector", "wait_for_url"):
        told(name)
    sys.argv = [str(suite)]
    runpy.run_path(str(suite), run_name="__main__")


if __name__ == "__main__":
    main()
