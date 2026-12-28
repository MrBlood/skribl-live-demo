"""Flip for the owner: the cat's flip on a desk, as it is (main, 5303) and with its Bloob (5001), light and dark; and the glide as a film, a phone's page in the Home Screen app."""
import json, re, sys, io
from PIL import Image
from playwright.sync_api import sync_playwright
S="/tmp/flip-rig/"; OUT=S+"owner/"
import os; os.makedirs(OUT, exist_ok=True)
CAT=re.search(r"window\.KEPTFLIP=(.*);\s*$", open(S+"flipcat.out.js").read(), re.S).group(1)
KEY="skribl_flip_autosave_v1"
POEM="Nobody asked her\nShe came with the house"
INIT="try { localStorage.setItem('skribl.hello.v1', '1'); localStorage.setItem('skribl_hints_seen', JSON.stringify({'flip-intro':1})); if (!localStorage.getItem('put')) { localStorage.setItem('put','1'); localStorage.setItem('%s', %s); } } catch (e) {}" % (KEY, CAT)
def up(pg, port):
    errs=[]; pg.on("pageerror", lambda e: errs.append(str(e)[:200]))
    pg.goto(f"http://localhost:{port}/flip"); pg.wait_for_function("() => window.__skriblBoot && __skriblBoot.flip && !document.getElementById('modeTab').hidden && frames.length === 6 && frames[0].strokes.length"); pg.wait_for_timeout(3600)
    pg.evaluate("() => { if (window.SkriblHints) SkriblHints.hide(); }"); pg.wait_for_timeout(500)
    return errs
def side(pg, to):
    pg.click(f'.mode-side[data-side="{to}"]'); pg.wait_for_function("(s) => window.SkriblSides && SkriblSides.side() === s && !SkriblSides.moving() && !document.querySelector('.mode-move')", arg=to); pg.wait_for_timeout(300)
what=sys.argv[1:]
with sync_playwright() as p:
    b=p.chromium.launch()
    if "desk" in what:
        for scheme in ("light","dark"):
            for port in (5311,5312):
                c=b.new_context(viewport={"width":1440,"height":900}, device_scale_factor=2, color_scheme=scheme); c.add_init_script(INIT); pg=c.new_page(); errs=up(pg,port)
                pg.screenshot(path=OUT+f"desk-{scheme}-{'now' if port==5311 else 'flip'}.png")
                if port==5312:
                    side(pg,"bloob"); pg.evaluate("() => SkriblSides.words.start()"); pg.keyboard.type(POEM); pg.wait_for_timeout(700); pg.screenshot(path=OUT+f"desk-{scheme}-bloob.png")
                print(scheme, port, errs, pg.evaluate("() => { const q = document.querySelector('.flip-wrap').getBoundingClientRect(); return [q.left,q.top,q.width,q.height]; }")); c.close()
    if "film" in what:
        for scheme in ("light","dark"):
            c=b.new_context(viewport={"width":402,"height":812}, device_scale_factor=2, is_mobile=True, has_touch=True, color_scheme=scheme); c.add_init_script(INIT); pg=c.new_page(); errs=up(pg,5312)
            side(pg,"bloob"); pg.evaluate("() => SkriblSides.words.start()"); pg.keyboard.type(POEM); pg.evaluate("() => document.activeElement.blur()"); pg.wait_for_timeout(600); side(pg,"skribl"); pg.wait_for_timeout(600)
            pg.evaluate("() => { window.hold = (t) => { RUNS.forEach((a) => { a.pause(); a.currentTime = t; }); return new Promise((ok) => requestAnimationFrame(() => requestAnimationFrame(ok))); }; }")
            HELD="""(to) => { const later = window.setTimeout; window.setTimeout = (f, ms, ...a) => later(f, ms === 980 ? 6e5 : ms, ...a);
              document.querySelector('.mode-side[data-side="' + to + '"]').click(); return new Promise((ok) => { const go = () => { const m = document.querySelector('.mode-move'); if (!m) return requestAnimationFrame(go); window.setTimeout = later; window.RUNS = document.getAnimations().filter((a) => a.effect.getTiming().duration === 480 && a.effect.getKeyframes().length > 20); hold(0).then(() => ok(RUNS.length)); }; go(); }); }"""
            shot=lambda: Image.open(io.BytesIO(pg.screenshot())).convert("RGB")
            frames=[(shot(),900)]
            for to in ("bloob","skribl"):
                pg.evaluate(HELD,to)
                for k in range(0,24): pg.evaluate("(t) => hold(t)", k*20); frames.append((shot(),40))
                pg.evaluate("() => RUNS.forEach((a) => a.play())"); pg.wait_for_function("() => !SkriblSides.moving() && !document.querySelector('.mode-move')"); pg.wait_for_timeout(500); frames.append((shot(),1100))
            for k,(im,ms) in enumerate(frames): im.save(OUT+f"film-{scheme}-{k:03d}.png")
            json.dump([ms for _,ms in frames], open(OUT+f"film-{scheme}.json","w")); print(scheme, len(frames), errs); c.close()
    b.close()
