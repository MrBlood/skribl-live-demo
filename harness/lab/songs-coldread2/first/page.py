"""The button's page in a real browser (a phone, 402 by 812), on a real server and a live-sized set of songs: part by part, PARTS=1,2,..."""
import pickle
from rig import *
from day import copydb
from playwright.sync_api import sync_playwright
PARTS = set(os.environ.get("PARTS", "1,2,3,4,5,6,7,8").split(",")); PORT = int(os.environ.get("PORT", 7180))
ERR = []
def see(b, srv, who, **kw):
    c = b.new_context(viewport={"width": 402, "height": 812}, device_scale_factor=2, is_mobile=True, has_touch=True, **kw); n, _, v = who.cookie.partition("=")
    c.add_cookies([{"name": n, "value": v, "url": srv.base}]); c.add_init_script("document.addEventListener('securitypolicyviolation', (e) => (window.__csp = window.__csp || []).push(e.violatedDirective + ' ' + e.blockedURI));")
    pg = c.new_page(); pg.set_default_timeout(20000); pg.on("pageerror", lambda e: ERR.append("pageerror " + str(e)[:200])); pg.on("console", lambda m: ERR.append("console " + m.text[:200]) if m.type == "error" else None); return pg
SAID = "() => ['[data-songs-name]', '[data-songs-meta]', '[data-songs-go]'].map((q) => { const e = document.querySelector(q); return e ? e.textContent.trim() : null; })"
ROOM = "() => [document.querySelector('[data-room-whole] .key-name').textContent, [...document.querySelectorAll('.room li')].map((e) => e.querySelector('b').textContent + ' ' + e.querySelector('span').textContent + ' bar ' + Math.round(parseFloat(getComputedStyle(e.querySelector('i'), '::before').width)) + 'px')]"
def press(pg): pg.evaluate("() => { const b = document.querySelector('[data-songs-go]'); b.scrollIntoView({ block: 'center' }); b.click(); }")
def watch(pg, secs, every=.1):
    out, end = [], time.time() + secs
    while time.time() < end:
        s = pg.evaluate(SAID)
        if not out or out[-1][1] != s: out.append((round(secs - (end - time.time()), 1), s))
        if s[2] is None or (s[2] not in ("Moving…", "Giving it back…", "Keep once") and len(out) > 1): break
        time.sleep(every)
    return out
def songs(url, n, size, srv, who, names=None):
    """`n` drawings made on what is live, each with a song of its own."""
    return [newpost(srv, who, drawing(i, 120, music=tune(wav(f"{names or 'pg'} {i}", size))), "x") for i in range(n)]
with sync_playwright() as pw:
    b = pw.chromium.launch()
    if "1" in PARTS:
        P, MADE = pickle.load(open(WORK + "/day.pkl", "rb")); url = copydb(); s = serve(CHANGE, url, PORT); pg = see(b, s, P["boss"]); pg.goto(s.base + "/running"); print("1. a live-sized site, pressed"); print("   ", pg.evaluate(SAID), pg.evaluate(ROOM)); press(pg); [print("   ", x) for x in watch(pg, 90)]; print("   ", pg.evaluate(ROOM)); print("    csp", pg.evaluate("() => window.__csp || []")); pg.reload(); print("    opened again:", pg.evaluate(SAID)); s.stop(); dropdb(url)
    if PARTS & {"2", "3", "4", "5", "6", "7", "8"}:
        url = newdb("page"); migrate(LIVE, url); live = serve(LIVE, url, PORT + 1); s = serve(CHANGE, url, PORT); P = people(CHANGE, url, ["boss", "juno"], admin=["boss"]); boss, juno = P["boss"], P["juno"]
        def odd():
            pid = newpost(live, juno, drawing(1, 120, music=tune(wav("odd", 60_000))), "odd"); sid = sid_of(url, pid); p = q(url, "select payload_json from skribl_posts where public_id = %s", sid)[0][0]; p["frames"][0]["music"]["data"] = "data:audio/wav;base64,UklGRg"; q(url, "update skribl_posts set payload_json = %s where public_id = %s", json.dumps(p), sid); return pid
        def finish():
            for r in q(url, "select public_id from social_posts"): juno.post(s, f"/p/{r[0]}/delete", {})
            boss.post(s, "/running/songs", {"tidy": True})
        if "2" in PARTS:
            print("2. one older drawing whose song can't be read, and ten whose can; the room busy just as it is asked for; the page opened again")
            odd(); songs(url, 10, 3_000_000, live, juno); pg = see(b, s, boss); pg.goto(s.base + "/running"); print("   ", pg.evaluate(SAID)); hold = psycopg.connect(url); hold.execute("select count(*) from skribl_posts"); press(pg); [print("   ", x) for x in watch(pg, 40)]; hold.rollback(); hold.close()
            pg.goto(s.base + "/running"); print("    opened again, nobody else there:", pg.evaluate(SAID), pg.evaluate(ROOM))
            for i in range(3): press(pg); time.sleep(.3); pg.wait_for_function("() => { const b = document.querySelector('[data-songs-go]'); return !b || !b.hasAttribute('aria-disabled'); }"); print("    pressed:", pg.evaluate(SAID))
            print("    the room is still", pg.evaluate(ROOM)[0], "; a good table would be", q(url, "select (select sum(pg_column_size(payload_json)) >> 20 from skribl_posts), pg_total_relation_size('skribl_posts') >> 20")); finish()
        if "3" in PARTS:
            print("3. a slow server, pressed twice and again; then the answer lost on the way back"); songs(url, 3, 100_000, live, juno, "three"); pg = see(b, s, boss); asked = []
            def slow(r): asked.append(json.loads(r.request.post_data)); time.sleep(2); r.continue_()
            pg.route("**/running/songs", slow); pg.goto(s.base + "/running"); press(pg); press(pg); pg.evaluate("() => document.querySelector('[data-songs-go]').click()"); [print("   ", x) for x in watch(pg, 40)]; print("    asked", asked); pg.unroute("**/running/songs")
            songs(url, 3, 100_000, live, juno, "threeb"); pg.goto(s.base + "/running"); n = []
            def lost(r):
                n.append(json.loads(r.request.post_data))
                if len(n) == 1: r.fetch(); r.abort()
                else: r.continue_()
            pg.route("**/running/songs", lost); press(pg); [print("   ", x) for x in watch(pg, 20)]; press(pg); time.sleep(.3); [print("   ", x) for x in watch(pg, 20)]; pg.unroute("**/running/songs")
            songs(url, 3, 100_000, live, juno, "threec"); pg.goto(s.base + "/running"); n.clear()
            def lost2(r):
                n.append(json.loads(r.request.post_data))
                if "tidy" in n[-1]: r.fetch(); r.abort()
                else: r.continue_()
            pg.route("**/running/songs", lost2); press(pg); print("    the last answer lost, the room given back:"); [print("   ", x) for x in watch(pg, 20)]; pg.unroute("**/running/songs"); finish()
        if "4" in PARTS:
            print("4. signed out meanwhile (from another device), or the page's token old"); songs(url, 3, 100_000, live, juno, "four"); pg = see(b, s, boss); pg.goto(s.base + "/running"); pg.context.clear_cookies(); press(pg); [print("   ", x) for x in watch(pg, 20)]; press(pg); time.sleep(1); print("    again:", pg.evaluate(SAID)); print("    what the server says:", raw(s, "POST", "/running/songs", b'{"after": 0}', {"Content-Type": "application/json"})[:1]); finish()
        if "5" in PARTS:
            print("5. left half way, and come back to with Back"); songs(url, 6, 100_000, live, juno, "five"); pg = see(b, s, boss); pg.goto(s.base + "/running"); k = []
            def hold5(r): k.append(r) if len(k) == 0 else r.continue_()
            pg.route("**/running/songs", hold5); press(pg); time.sleep(.5); print("   ", pg.evaluate(SAID)); pg.evaluate("() => { location.href = '/how'; }"); pg.wait_for_url("**/how"); time.sleep(.5); pg.go_back(); time.sleep(1.5); print("    back:", pg.url.split(s.base)[1], pg.evaluate(SAID), "restored whole:", pg.evaluate("() => performance.getEntriesByType('navigation')[0].type"), "disabled", pg.evaluate("() => document.querySelector('[data-songs-go]').hasAttribute('aria-disabled')")); press(pg); [print("   ", x) for x in watch(pg, 20)]; finish()
        if "6" in PARTS:
            print("6. in two tabs at once"); songs(url, 24, 3_000_000, live, juno, "six"); x, y = see(b, s, boss), see(b, s, boss); x.goto(s.base + "/running"); y.goto(s.base + "/running"); press(x); time.sleep(.4); press(y); a_, b_, end = [], [], time.time() + 60
            while time.time() < end:
                for pg_, o in ((x, a_), (y, b_)):
                    v = pg_.evaluate(SAID)
                    if not o or o[-1] != v: o.append(v)
                if all(o[-1][2] is None or o[-1][2] in ("Give it back", "Try again", "Go on") for o in (a_, b_)): break
                time.sleep(.1)
            print("    one:", *a_, sep="\n        "); print("    the other:", *b_, sep="\n        "); finish()
        if "7" in PARTS:
            print("7. plays move the last of them between the page's opening and the press"); pids = songs(url, 2, 100_000, live, juno, "seven"); pg = see(b, s, boss); pg.goto(s.base + "/running"); print("   ", pg.evaluate(SAID)); [NOBODY.get(s, f"/api/skribls/{sid_of(url, p)}") for p in pids]; press(pg); [print("   ", x) for x in watch(pg, 20)]; finish()
        if "8" in PARTS:
            print("8. no signal at all"); songs(url, 2, 100_000, live, juno, "eight"); pg = see(b, s, boss); pg.goto(s.base + "/running"); pg.context.set_offline(True); press(pg); [print("   ", x) for x in watch(pg, 20)]; pg.context.set_offline(False); press(pg); time.sleep(.2); [print("   ", x) for x in watch(pg, 20)]; finish()
        print("log:", open(s.log.name).read()[-400:])
    print("errors on the page:", ERR[:10]); b.close()
