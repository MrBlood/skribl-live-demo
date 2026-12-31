"""The four faces kept as their people's own, by the site's own hands: placed in the circle (lib/faceframe.js), their cards made, and posted from their own page."""
import json, pathlib, sys
from playwright.sync_api import sync_playwright
HERE = pathlib.Path(__file__).resolve().parent; SITE = HERE.parent/'site'; sys.path.insert(0, str(HERE)); import people
site = json.load(open(SITE/'site.json')); state = json.load(open(SITE/'STATE.json')); WHO = {'juno': 'juno', 'pip_test': 'pug', 'theo': 'cat', 'mira': 'snail'}
with sync_playwright() as pw:
    b = pw.chromium.launch()
    for h, n in WHO.items():
        r = json.load(open(HERE/f'rec_{n}.json')); st = [dict(x=x, y=y, size=s, t=t, color=c, erase=bool(e), start=bool(f)) for x, y, s, t, c, e, f in r['strokes'][:r['base']]]
        k = r['size'][0] / 700; sq = dict(zip(('x', 'y', 'side'), (v * k for v in people.ROOM[n])))
        ctx = b.new_context(viewport={'width': 900, 'height': 900}); ctx.add_cookies(state['people'][h]['cookies']); pg = ctx.new_page(); pg.goto(f"{site['base']}/@{h}"); pg.wait_for_timeout(1200)
        out = pg.evaluate("""async ([st, sq, size, paper]) => {
          const starts = st.map((p, i) => p.start ? i : -1).filter((i) => i >= 0), groups = starts.map((a, i) => (starts[i + 1] ?? st.length) - a);
          const whole = { version: 2, schemaVersion: 2, playbackMode: 'replay', playSpeed: 'auto', pauseMode: 'tight', canvasSize: { cssWidth: size, cssHeight: size, dpr: 1 }, frames: [{ strokes: st, strokeGroups: groups, background: { color: paper } }] };
          const made = SkriblFaceFrame.place(whole, sq, 707), pics = await SkriblFaceFrame.cards(made, document.querySelector('[data-skribl-face-maker] .skribl-inline'));
          made.thumbnail = pics.full; if (pics.small) made.thumbnailSmall = pics.small;
          const r = await fetch(document.getElementById('facePad').dataset.save, { method: 'POST', credentials: 'same-origin', headers: { 'Content-Type': 'application/json', 'X-Social-CSRF': document.querySelector('meta[name="social-csrf"]').content }, body: JSON.stringify({ payload: made }) });
          return [r.status, await r.text().then((t) => t.slice(0, 160))]; }""", [st, sq, r['size'][0], r['paper']])
        print(h, n, out); ctx.close()
    b.close()
