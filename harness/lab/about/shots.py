"""THE SCREENS THE EIGHT IDEAS STAND ON: Blooby's own, from the practice site, on the owner's phone's own frame (ownphone.py), light and dark, and where things are on each.
shots.py [NAME ...] -> screens/<name>-<light|dark>.png at 2x, and screens/where.json."""
import json, pathlib, sys
sys.path[:0] = ['/home/user/skribl-live-demo/harness', '/home/user/skribl-live-demo/harness/tools']
from playwright.sync_api import sync_playwright
HERE = pathlib.Path(__file__).resolve().parent; OUT = HERE / 'screens'; OUT.mkdir(exist_ok=True)
S = pathlib.Path('/tmp/claude-0/s/651654901693/scratchpad/site'); BASE = json.loads((S / 'site.json').read_text())['base']; ST = json.loads((S / 'STATE.json').read_text())
BOX = "(q) => { const e = [...document.querySelectorAll(q)].find((x) => x.getClientRects().length); if (!e) return null; const r = e.getBoundingClientRect(), s = getComputedStyle(e); return { x: r.x, y: r.y, w: r.width, h: r.height, r: s.borderTopLeftRadius, bg: s.backgroundColor }; }"
where = json.loads((OUT / 'where.json').read_text()) if (OUT / 'where.json').exists() else {}

def open_(b, who, dark, h=812):
    ctx = b.new_context(viewport={'width': 402, 'height': h}, is_mobile=True, has_touch=True, device_scale_factor=2, color_scheme='dark' if dark else 'light', reduced_motion='reduce')
    if who: ctx.add_cookies([{k: v for k, v in c.items() if k in ('name', 'value', 'domain', 'path', 'httpOnly', 'secure', 'sameSite')} for c in ST['people'][who]['cookies']])
    ctx.add_init_script("try { localStorage.setItem('skribl.hello.v1', '1'); localStorage.setItem('skribl.hello.v2', '1'); sessionStorage.setItem('blooby.splash.launch', '1'); localStorage.setItem('skribl.tips.off', '1'); } catch (e) {}")
    return ctx, ctx.new_page()

def keep(pg, name, dark, **q):
    pg.screenshot(path=str(OUT / f"{name}-{'dark' if dark else 'light'}.png"))
    where[name + ('-dark' if dark else '-light')] = {k: pg.evaluate(BOX, v) for k, v in q.items()}
    (OUT / 'where.json').write_text(json.dumps(where, indent=1))

def post(b, dark):
    ctx, pg = open_(b, 'mira', dark); pg.goto(BASE + '/p/' + CAT); pg.wait_for_function("() => { const p = document.querySelector('.post-page [data-skribl-inline]'); return p && p._skriblInline; }"); pg.wait_for_timeout(900)
    keep(pg, 'post', dark, paper='.post-page [data-skribl-inline]', title='.post-page .post-title, .post-page h1', head='.post-page .post-head, .post-page header'); ctx.close()

def empty(b, dark):
    ctx, pg = open_(b, 'pip_test', dark); pg.goto(BASE + '/activity'); pg.wait_for_timeout(700)
    keep(pg, 'activity', dark, empty='.act-empty', icon='.act-empty .si-icon', button='.act-empty .btn', title='.act-empty-title'); ctx.close()

def home(b, dark):
    ctx, pg = open_(b, 'mira', dark); pg.goto(BASE + '/?feed=following'); pg.wait_for_timeout(900)
    y = pg.evaluate("() => { const e = document.querySelector('.fo-caught'); if (!e) return null; e.scrollIntoView({ block: 'center' }); return e.getBoundingClientRect().y; }"); print('caught at', y); pg.wait_for_timeout(700)
    keep(pg, 'caught', dark, caught='.fo-caught', fresh='.fo-fresh'); ctx.close()

def pad(b, dark):
    ctx, pg = open_(b, 'mira', dark); pg.goto(BASE + '/skribl-pad'); pg.wait_for_function("() => !!window.__skriblBoot && !!document.getElementById('sidePill')"); pg.wait_for_timeout(1500)
    keep(pg, 'pad', dark, paper='.canvas-wrap', bar='.app-header, header'); ctx.close()

def activity(b, dark):
    for who in ('mira', 'theo', 'juno', 'owner'):
        ctx, pg = open_(b, who, dark); pg.goto(BASE + '/activity'); pg.wait_for_timeout(900); t = pg.evaluate("() => document.querySelector('main').innerText.replace(/\\s+/g, ' ').slice(0, 400)"); print(who, t)
        keep(pg, 'act-' + who, dark, first='.act-list li'); ctx.close()

def studio(b, dark):
    ctx, pg = open_(b, 'mira', dark); pg.goto(BASE + '/studio'); pg.wait_for_timeout(1500)
    keep(pg, 'studio', dark, board='.st-board', title='.st-ttl', acts='.st-acts'); ctx.close()

def letters(b, dark):
    ctx, pg = open_(b, 'pip_test', dark); pg.goto(BASE + '/letters'); pg.wait_for_timeout(700); pg.evaluate("() => { const i = document.querySelector('.act-empty .si-icon'); }")
    keep(pg, 'letters', dark, empty='.act-empty', icon='.act-empty .si-icon', button='.act-empty .btn, .act-empty a', title='.act-empty-title', words='.act-empty-words'); print(where['letters' + ('-dark' if dark else '-light')]); ctx.close()

def hint(b, dark):
    ctx, pg = open_(b, 'mira', dark); pg.goto(BASE + '/skribl-pad'); pg.wait_for_function("() => !!window.__skriblBoot && !!document.getElementById('sidePill')"); pg.wait_for_timeout(1500)
    print(pg.evaluate("() => { const w = document.querySelector('.canvas-wrap'), all = [...w.querySelectorAll('*')].filter((e) => e.getClientRects().length && /Draw anything/.test(e.textContent)); return all.map((e) => [e.id, e.className, Object.values(e.getBoundingClientRect().toJSON()).slice(0, 4).map(Math.round)]); }")); ctx.close()

# THE PAGES AS THEY WOULD BE, laid out by the site's own styles with a line or two of its own changed, and him not on them yet.
def letters2(b, dark):
    ctx, pg = open_(b, 'pip_test', dark); pg.goto(BASE + '/letters'); pg.wait_for_timeout(600)
    pg.evaluate("() => { const e = document.querySelector('.act-empty'), i = e.querySelector('.si-icon'), t = e.querySelector('.act-empty-title'), b = e.querySelector('.btn, a'); const by = t.getBoundingClientRect().y - i.getBoundingClientRect().y; i.style.display = 'none'; b.style.marginTop = (parseFloat(getComputedStyle(b).marginTop) + by) + 'px'; }"); pg.wait_for_timeout(200)
    keep(pg, 'letters2', dark, button='.act-empty .btn, .act-empty a', title='.act-empty-title', words='.act-empty-words'); print(where['letters2' + ('-dark' if dark else '-light')]); ctx.close()

def caught2(b, dark):
    ctx, pg = open_(b, 'mira', dark); pg.goto(BASE + '/?feed=following'); pg.wait_for_timeout(900)
    pg.evaluate("() => { const e = document.querySelector('.fo-caught'), s = e.querySelector('svg'); if (s) s.style.display = 'none'; e.style.cssText += ';display:block;text-align:center;padding-top:122px;'; scrollTo(0, scrollY + e.getBoundingClientRect().y - 250); }"); pg.wait_for_timeout(600)
    keep(pg, 'caught2', dark, caught='.fo-caught', words='.fo-caught span', fresh='.fo-fresh'); print(where['caught2' + ('-dark' if dark else '-light')]); ctx.close()

def activity2(b, dark):
    ctx, pg = open_(b, 'juno', dark); pg.goto(BASE + '/activity'); pg.wait_for_timeout(700)
    pg.evaluate("(dark) => { const h = document.querySelector('.act-sec'), c = document.createElement('section'); c.className = 'try-card'; c.style.cssText = 'height:348px;margin:4px 0 18px;border-radius:18px;padding:18px 18px 0;text-align:center;background:' + (dark ? 'linear-gradient(#2a2350,#1f1a3d)' : 'linear-gradient(#e6ddff,#d3c6ff)'); c.innerHTML = '<p style=\"margin:0;font-size:20px;line-height:1.25;font-weight:750;letter-spacing:-.01em;color:' + (dark ? '#f3efff' : '#1f1b2e') + '\">Theo drew back on your cat</p><p style=\"margin:3px 0 0;font-size:15px;line-height:1.35;color:' + (dark ? '#cfc6ee' : '#43366f') + '\">Your first one</p>'; h.before(c); }", dark); pg.wait_for_timeout(300)
    keep(pg, 'activity2', dark, card='.try-card'); print(where['activity2' + ('-dark' if dark else '-light')]); ctx.close()

CAT = 'WLaUlmJd0GI'
if __name__ == '__main__':
    want = sys.argv[1:] or ['post', 'empty', 'home', 'pad', 'activity', 'studio']
    with sync_playwright() as p:
        b = p.chromium.launch()
        for n in want:
            for dark in (False, True):
                try: globals()[n](b, dark)
                except Exception as e: print(n, dark, 'STOPPED', str(e).splitlines()[0][:200])
        b.close()
    print(json.dumps(where)[:1500])
