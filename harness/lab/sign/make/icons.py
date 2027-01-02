from mock import *
with sync_playwright() as pw:
    b = pw.chromium.launch(); s = See(b, owner, **PHONE); pg = s.pg
    pg.goto(BASE + f"/p/{pids['purple']}"); pg.wait_for_timeout(900)
    pg.evaluate("() => document.querySelector('.post-page .skribl-inline-full').click()"); pg.wait_for_timeout(1500)
    got = pg.evaluate("""() => ({ btns: [...document.querySelectorAll('.player-bar.is-smart button')].filter((e) => e.getClientRects().length).map((e) => { const r = e.getBoundingClientRect(); return [e.getAttribute('aria-label') || e.textContent, e.innerHTML, [r.left, r.top, r.width, r.height].map(Math.round)]; }),
      exit: (document.querySelector('.full-exit') || {}).innerHTML, name: (() => { const e = document.querySelector('.fb-who, .full-who, .skfull-who'); return e ? e.outerHTML : [...document.querySelectorAll('.watch-full *, .skfull *')].map((e) => e.className).filter((c) => typeof c === 'string' && /who|name|title/.test(c)).slice(0, 8); })() })""")
    json.dump(got, open(OUT + "icons.json", "w"), indent=1)
    for n, h, r in got["btns"]: print(n, r, h[:110])
    print("exit", (got["exit"] or "")[:200]); print("name", str(got["name"])[:300])
    # the words in Skribl's own hand, as its Pad writes them
    pg.goto(BASE + "/skribl-pad"); pg.wait_for_timeout(2500)
    pg.evaluate("() => window.SkriblHints && SkriblHints.hide()")
    b.close()
