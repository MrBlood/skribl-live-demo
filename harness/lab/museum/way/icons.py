"""The Pad's own tools on a phone, as they are drawn: each button's picture as the page has it, on both sides of the paper, light and dark, with its place and its colours."""
import json, sys
sys.path[:0] = ["/home/user/skribl-live-demo/harness/tools", "/home/user/skribl-live-demo/harness"]
import ownphone
from playwright.sync_api import sync_playwright
JS = """() => [...document.querySelectorAll('#toolBar button, #toolBar [role=button]')].filter(b => b.offsetWidth && getComputedStyle(b).visibility !== 'hidden').map(b => { const r = b.getBoundingClientRect(), v = [...b.querySelectorAll('svg')].filter(s => s.getBoundingClientRect().width > 4), s = getComputedStyle(b); return { id: b.id, label: b.getAttribute('aria-label') || b.textContent.trim().slice(0, 20), x: +r.left.toFixed(1), y: +r.top.toFixed(1), w: +r.width.toFixed(1), h: +r.height.toFixed(1), bg: s.backgroundColor, color: s.color, op: s.opacity, r: s.borderRadius,
  svg: v.map(e => { const c = e.cloneNode(true), all = [e, ...e.querySelectorAll('*')], cop = [c, ...c.querySelectorAll('*')]; all.forEach((n, i) => { const k = getComputedStyle(n), o = cop[i]; o.removeAttribute('class'); o.removeAttribute('id'); for (const p of ['fill', 'stroke', 'stroke-width', 'stroke-linecap', 'stroke-linejoin', 'opacity', 'fill-rule']) { const v = k.getPropertyValue(p); if (v && v !== 'none' || p === 'fill' || p === 'stroke') o.setAttribute(p, v); } if (k.display === 'none') o.setAttribute('display', 'none'); }); const q = e.getBoundingClientRect(); c.setAttribute('width', q.width); c.setAttribute('height', q.height); return [c.outerHTML, +(q.left - r.left).toFixed(1), +(q.top - r.top).toFixed(1)]; }) }; })"""
out = {}
with sync_playwright() as pw:
    b = pw.chromium.launch()
    for th in ("light", "dark"):
        c = b.new_context(color_scheme=th, **ownphone.SCREEN); ownphone.dress(c); q = c.new_page(); ownphone.frame(q); q.goto("http://127.0.0.1:5001/skribl-pad"); q.wait_for_timeout(1800); out[th + "0"] = q.evaluate(JS)
        q.click('.mode-side[data-side="bloob"]'); q.wait_for_timeout(1500); out[th + "1"] = q.evaluate(JS); c.close()
    b.close()
json.dump(out, open("way/icons.json", "w")); [print(k, [(i["id"], i["label"][:14], i["x"], i["w"], i["bg"][:24], len("".join(s[0] for s in i["svg"]))) for i in v]) for k, v in out.items()]
