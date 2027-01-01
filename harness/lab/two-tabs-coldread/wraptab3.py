"""In a real browser: Juno opens Wrap it again on a drawing she has changed since (the address has the id it had before): what the Pad shows her, and what Save the wrap says."""
from kit import *
from playwright.sync_api import sync_playwright
import namesite as N2
kit = person("kit", "Kit Vale")
with sync_playwright() as pw:
    b = pw.chromium.launch()
    for answered in (False, True):
        clear(); pid = new(); v0 = sid_of(pid)
        if answered: assert Asks(kit).post("/posts", {"words": "", "draw_back": pid, "payload": drawing(lines=[line("#e00000", (.2, .2), (.8, .2))])}).get("ok")
        assert save(pid) == 200; v1 = sid_of(pid)
        for turn in (1,):
            s = N2.See(b, juno); pg = s.pg; got = []
            pg.on("response", lambda r: got.append((r.request.method, r.status, r.url.split(BASE)[-1][:60])) if "/api/skribls/" in r.url else None)
            pg.goto(f"{BASE}/skribl-pad?wrap={v0}"); pg.wait_for_selector("#postSubmitBtn", state="visible", timeout=20000); pg.wait_for_timeout(900)
            pg.evaluate("() => { postWrapRange.value = String(Math.round(+postWrapRange.max * 0.5)); postWrapRange.dispatchEvent(new Event('input')); }"); pg.wait_for_timeout(500)
            try: pg.wait_for_function("() => !document.querySelector('#postSubmitBtn').disabled", timeout=8000); pg.click("#postSubmitBtn")
            except Exception as e: got.append(("could not press", str(e)[:80], ""))
            pg.wait_for_timeout(1800)
            words = pg.evaluate("() => [...document.querySelectorAll('#postModal *, .post-modal *, [role=status], [role=alert], .toast')].filter(e => !e.children.length && e.getClientRects().length && /chang|wrap.*saved|couldn|open it again|not found/i.test(e.textContent)).map(e => e.textContent.trim()).filter((x, i, a) => a.indexOf(x) === i).slice(0, 4)")
            print(f"{NAME:12} {'drawn back on' if answered else 'not drawn back on'}, opened by the earlier id, time {turn}: {got} | it says: {words} | at {pg.url.split(BASE)[-1][:40]} | the drawing as it is has a wrap: {'wrap' in (one('select cast(payload_json as text) from skribl_posts where public_id = ?', v1)[0] or '') and json.loads(one('select cast(payload_json as text) from skribl_posts where public_id = ?', v1)[0]).get('wrap')}")
            s.ctx.close()
    b.close()
bye()
