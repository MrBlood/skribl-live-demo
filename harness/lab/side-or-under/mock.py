"""The four tabs at the side as they are, and underneath: the real editors, a drawing made with the real pen. mock.py EDITOR THEME WIDTHxHEIGHT"""
import sys, json, math, os
sys.path[:0] = ["/home/user/skribl-live-demo", "/home/user/skribl-live-demo/harness", "/tmp/claude-0/s/530479438032/scratchpad/lab/harness/lab/bloob-back"]
import waits
from art import smooth, ringk, sitting
from playwright.sync_api import sync_playwright
OUT = "/tmp/claude-0/s/530479438032/scratchpad/side/pics/"; os.makedirs(OUT, exist_ok=True)
ED, TH = (sys.argv + ["pad", "light"])[1:3]; W, H = (int(x) for x in (sys.argv[3] if len(sys.argv) > 3 else "1440x900").split("x")); WHAT = (sys.argv[4] if len(sys.argv) > 4 else "side,under").split(",")
ROUTE = {"pad": "/skribl-pad", "flip": "/flip"}[ED]
NOTABS = "(() => { let v; Object.defineProperty(window, 'SkriblChromeFit', { configurable: true, get: () => v, set: (x) => { v = x; if (x && x.tabs) x.tabs = () => { document.documentElement.classList.remove('side-tabs-on'); return false; }; } }); })()"
BELOW = "(() => { let v; Object.defineProperty(window, 'skriblDrawers', { configurable: true, get: () => v, set: (x) => { v = x && Object.assign(function (...a) { const c = x(...a); c.side = () => {}; return c; }, x); } }); })()"
QUIET = "(t) => 0"
ROW = """() => { const ic = (n) => { const s = document.querySelector('.sd-tab[data-drawer="' + n + '"] svg').cloneNode(true); return s; };
  const g = document.getElementById('toolGroup'), more = document.getElementById('toolMoreBtn'), t = document.createElement('button'); t.type = 'button'; t.className = 'tool-btn'; t.id = 'mkText';
  const l = document.createElement('span'); l.className = 'tool-btn-label lbl-own'; l.textContent = 'Text'; t.append(ic('text'), l); g.insertBefore(t, more);
  const m = document.getElementById('mediaOpenBtn'); for (const n of ['photo', 'music']) { const b = m.cloneNode(false); b.id = 'mk-' + n; b.append(ic(n)); m.before(b); } m.style.display = 'none';
  const st = document.createElement('style'); st.textContent = '.mk-tabs-off #mediaTabs { display: none !important; } #mk-photo svg, #mk-music svg { width: 24px; height: 24px; } #drawFullBtn { display: flex !important; } #toolBar { overflow: visible !important; transform: translateX(-23px); }'; document.head.append(st); document.body.classList.add('mk-tabs-off'); window.dispatchEvent(new Event('resize')); }"""
def ink(pg, n):
    """The n-th color of the pen's own row, picked as it is picked."""
    pg.evaluate("(n) => { const w = [...document.querySelectorAll('#drawPanel button[data-color]')]; if (w[n]) w[n].click(); }", n)
def draw(pg):
    sel = "#canvas" if ED == "pad" else "#pad"
    r = pg.evaluate("(s) => { const r = document.querySelector(s).getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }", sel); k = r[2] / r[3]
    fine = lambda P: smooth(P, 5) if len(P) > 4 else P      # noqa: E731
    def go(lines):
        for P in lines:
            X = [(r[0] + a * r[2], r[1] + b * r[3]) for a, b in P]; pg.mouse.move(*X[0]); pg.mouse.down()
            for q in X[1:]: pg.mouse.move(*q)
            pg.mouse.up()
    hill = smooth([(.05, .8), (.2, .745), (.42, .7), (.6, .695), (.8, .73), (.95, .79)], 12)
    def who(x, lean):
        """Somebody sitting, seen from behind: a round head, and their back."""
        seat, tall, out = .694, .15, sitting(x, .694, .15, k, lean)
        cx, cy, r0 = x + lean * tall, seat - .84 * tall * k, .17 * tall
        return [[(cx + r0 * math.cos(-1.9 + 6.5 * i / 50), cy + r0 * k * math.sin(-1.9 + 6.5 * i / 50)) for i in range(51)], *[fine(q) for q in out[1:]]]
    dark = TH == "dark"
    ink(pg, 1 if dark else 7); go([hill, *who(.44, .1), *who(.58, -.12)])
    ink(pg, 0); go([[(.74 + .075 * math.cos(-2 + 6.5 * i / 80) * (1 + .018 * math.sin(6.5 * i / 80 * 2)), .25 + .075 * k * math.sin(-2 + 6.5 * i / 80)) for i in range(81)]])
    ink(pg, 3); go([[(a + math.cos(t) * s * .35, b + math.sin(t) * s * k * .35), (a + math.cos(t) * s, b + math.sin(t) * s * k)] for a, b, s in ((.26, .2, .017), (.16, .37, .013), (.5, .14, .013), (.88, .46, .013)) for t in (0, 1.57, 3.14, 4.71)])
    ink(pg, 0)
if __name__ == "__main__":
  with sync_playwright() as p:
      b = p.chromium.launch()
      for what in WHAT:
          c = b.new_context(viewport={"width": W, "height": H}, device_scale_factor=2, color_scheme=TH, reduced_motion="reduce")
          c.add_init_script("try { localStorage.setItem('skribl.hints', 'off'); localStorage.setItem('skribl-hints', 'off'); } catch (e) {}")
          if what != "side": c.add_init_script(NOTABS)
          if what == "below": c.add_init_script(BELOW)
          pg = c.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:160]))
          pg.goto("http://127.0.0.1:5001" + ROUTE); pg.wait_for_function(waits.EDITOR_UP, polling=50); pg.wait_for_timeout(1200)
          draw(pg); pg.wait_for_timeout(300)
          if what in ("under", "below"): pg.evaluate(ROW)
          pg.mouse.move(W - 4, H - 4); pg.wait_for_timeout(500)
          tag = f"{ED}-{TH}-{W}-{what}"
          pg.screenshot(path=f"{OUT}{tag}-closed.png")
          if what in ("side", "under") and ED == "pad" and W == 1440:
              # Where it is picked: the three dots, Settings, a row of its own.
              pg.evaluate("""(on) => { const pg = document.querySelector('[data-menu-page=settings]'), rows = [...pg.querySelectorAll('.menu-row')], r = rows[1].cloneNode(true); r.id = 'mkRow';
                const l = r.querySelector('.menu-row-label'); l.firstChild.textContent = 'Tabs'; l.querySelector('.menu-row-sub').textContent = 'Pen, Text, Photo, Music';
                const s = r.querySelector('.seg'); s.id = 'mkSeg'; const b = [...s.querySelectorAll('button')]; b[0].textContent = 'Side'; b[1].textContent = 'Underneath'; b.forEach((e) => { e.removeAttribute('data-hints'); e.classList.remove('on'); }); b[on].classList.add('on'); rows[0].after(r); }""", 0 if what == "side" else 1)
              pg.evaluate("() => { (document.getElementById('menuBtn') || document.querySelector('[aria-label=Menu], .menu-btn, #moreMenuBtn')).click(); }"); pg.wait_for_timeout(450)
              pg.evaluate("() => document.getElementById('menuSettingsItem').click()"); pg.wait_for_timeout(500)
              pg.evaluate("() => { const s = document.getElementById('mkSeg'), on = s.querySelector('.on'), k = s.querySelector('.seg-slider'); k.style.cssText = 'left:' + on.offsetLeft + 'px;width:' + on.offsetWidth + 'px;transform:none'; }"); pg.wait_for_timeout(300)
              pg.screenshot(path=f"{OUT}{tag}-settings.png"); print("menu", pg.evaluate("() => { const r = document.getElementById('mkRow').getBoundingClientRect(); return [r.left, r.top, r.width, r.height].map(Math.round); }"))
              pg.keyboard.press("Escape"); pg.wait_for_timeout(400); pg.keyboard.press("Escape"); pg.wait_for_timeout(400)
          if what == "side": pg.click('#sideTabs [data-drawer="draw"]')
          else: pg.click("#penToolBtn")
          pg.mouse.move(W - 4, H - 4); pg.wait_for_timeout(700); pg.screenshot(path=f"{OUT}{tag}-pen.png")
          if what == "side": pg.click('#sideTabs [data-drawer="photo"]')
          else:
              pg.evaluate("() => { document.getElementById('mediaOpenBtn').click(); const a = document.getElementById('mk-photo'), m = document.getElementById('mediaOpenBtn'); if (!a) return; a.className = m.className; a.setAttribute('aria-expanded', 'true'); }")
          pg.mouse.move(W - 4, H - 4); pg.wait_for_timeout(700); pg.screenshot(path=f"{OUT}{tag}-photo.png")
          row = pg.evaluate("() => { const r = [...document.querySelectorAll('.toolbar button, .flip-tools button')].filter((e) => e.getClientRects().length && e.getBoundingClientRect().width).map((e) => e.getBoundingClientRect()); return [Math.round(Math.min(...r.map((x) => x.left))), Math.round(Math.max(...r.map((x) => x.right)))]; }")
          print(tag, "row from/to", row, errs); c.close()
      b.close()
