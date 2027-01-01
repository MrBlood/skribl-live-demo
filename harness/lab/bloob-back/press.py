"""The pen pressed on each: what lies under it. press.py NAME[:side] ... [dark] [desk]"""
from kit import *
dark, big = "dark" in sys.argv, "desk" in sys.argv; names = [a for a in sys.argv[1:] if a not in ("dark", "desk")]; ids = json.load(open(OUT + "/ids.json")); tag = ("-desk" if big else "") + ("-dark" if dark else "")
with sync_playwright() as p:
    b = p.chromium.launch()
    for a in names:
        n, _, side = a.partition(":"); pg = (desk if big else phone)(b, who="rook_test", dark=dark, scale=1); pg.goto(BASE + "/p/" + ids[n]); pg.wait_for_timeout(1500)
        if side: pg.evaluate("() => document.querySelector('.post-art [data-skribl-name]').click()"); pg.wait_for_timeout(5200)
        up = pg.evaluate("() => { const n = document.querySelector('.post-art [data-skribl-name], .post-art [data-skribl-words]'); return n && n._two && n._two.side(); }")
        shot(pg, f"card-{n}{side}{tag}")
        with pg.expect_response(lambda r: "/drawback" in r.url) as got: pg.evaluate("() => [...document.querySelectorAll('[data-drawback]')].find((e) => e.getClientRects().length).click()")
        j = got.value.json(); f = (j.get("payload") or {"frames": [{}]})["frames"][0]
        print(a, "looking at", up, "asked", got.value.url.split("/p/")[1], got.value.status, "points", len(f.get("strokes", [])), "size", (j.get("payload") or {}).get("canvasSize"), "reads", (j.get("payload") or {}).get("reads"), j.get("error"), len(got.value.body()) // 1024, "KB")
        try: fr = editor(pg); pg.wait_for_timeout(1500); shot(pg, f"pen-{n}{side}{tag}"); print("  ", fr.evaluate("() => SkriblDrawBack.state()"))
        except Exception as e: print("  no editor", str(e)[:120]); shot(pg, f"pen-{n}{side}{tag}")
        pg.context.close()
    print(ERR[:5]); b.close()
