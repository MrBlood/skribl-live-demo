from mock import *
from PIL import Image
NOW = ""
W = ".player-bar.is-smart :is(.player-time > span, .rl-drawn, .rl-m, .rl-skip)"
def own(ground, ink):      # A: no white light; where a line runs under them, the words sit in a gap of the drawing's own ground (said by the fade, which has read it)
    e = ", ".join(f"{dx}px {dy}px 1px {ground}" for dx, dy in ((2, 0), (-2, 0), (0, 2), (0, -2), (1.5, 1.5), (-1.5, 1.5), (1.5, -1.5), (-1.5, -1.5)))
    return f"{W}.t-light, {W}.t-dark {{ text-shadow: {e} !important; color: {ink} !important; }} {W}.t-light b, {W}.t-dark b {{ color: {ink} !important; }}"
def pill(light):      # B: the words on the same glass the buttons and the name have
    g = ("rgba(255,255,255,.68)", "rgba(255,255,255,.9)", "#241a52") if light else ("rgba(124,92,255,.3)", "rgba(201,188,255,.42)", "#fff")
    return f"{W} {{ text-shadow: none !important; }} .player-bar.is-smart .replay-line .rl-words, .player-bar.is-smart .replay-line > :first-child {{ background: {g[0]}; border: 1px solid {g[1]}; border-radius: 999px; padding: 5px 6px 5px 14px; }} .player-bar.is-smart .rl-speed {{ border-color: transparent !important; box-shadow: none !important; }} .player-bar.is-smart .player-time > span {{ background: {g[0]}; border: 1px solid {g[1]}; border-radius: 999px; padding: 2px 8px; }}"
with sync_playwright() as pw:
    b = pw.chromium.launch()
    for name, pid in pids.items():
        if name not in ('purple', 'purple, lines under', 'night, lines under'): continue
        ground = S_[name][0]; light = ground != "#17131f"
        s = See(b, owner, **{**PHONE, "device_scale_factor": 3}); pg = s.pg
        pg.goto(BASE + f"/p/{pid}"); pg.wait_for_timeout(900)
        pg.evaluate("() => document.querySelector('.post-page .skribl-inline-full').click()"); pg.wait_for_timeout(1500)
        pg.evaluate("() => { const b = document.querySelector('.watch-full #playerPlayBtn, .player-bar .player-btn.primary, .player-bar [aria-label=Pause]'); if (b && /Pause/.test(b.getAttribute('aria-label'))) b.click(); }"); pg.wait_for_timeout(900)
        part = .56 if name == "purple" else 1
        print(name, pg.evaluate("(f) => { const p = document.querySelector('.post-page .skribl-inline')._skriblInline || {}; const q = p.state(); if (p.seek) p.seek(q.totalMs * f); return [Object.keys(p).filter((k) => /seek|pause|play/.test(k)), q.totalMs, p.state().elapsedMs, p.state().state]; }", part)); pg.wait_for_timeout(700)
        if 0:
            print(pg.evaluate("() => { const l = document.querySelector('.player-bar.is-smart .replay-line'); return l ? l.outerHTML.slice(0, 900) : [...document.querySelectorAll('.player-bar')].map((e) => e.className); }"))
        ink = "#120c2e" if light else "#ffffff"
        for opt, css in (("now", NOW), ("A", own(ground, ink)), ("B", pill(light))):
            h = pg.add_style_tag(content=css) if css else None
            for k in range(3): pg.mouse.move(180 + 8 * k, 300 + 5 * k); pg.evaluate("() => ['pointermove', 'mousemove', 'touchstart'].forEach((t) => document.querySelector('.player-bar').dispatchEvent(new Event(t, { bubbles: true })))"); pg.wait_for_timeout(60)
            pg.wait_for_timeout(420)
            pg.screenshot(path=OUT + f"{name.replace(', ', '_').replace(' ', '-')}_{opt}.png")
            if h: h.evaluate("(e) => e.remove()")
        s.close()
    b.close()
