"""The page itself, in a browser (a phone), on a copy of the day's site, and what it ends by saying beside what is so. browser.py <scene,...>
 crowd     five people post, play, change and take back while it is pressed
 tabs      two tabs pressed within a second of each other
 killed    the server killed (-9) in the middle of the moving, and again in the middle of the giving back; started again; the same page pressed on
 pgkilled  the database's own processes killed in the middle of both (its connections cut)
 out       signed out in another tab as it goes
 care      somebody's own VACUUM of the same table begins halfway through the giving back"""
from pagelib import *
def truth(url): return dict(sizes(url), inside=q(url, "select count(*) from skribl_posts p where has_audio and not exists (select 1 from skribl_post_media m join skribl_songs s on s.key = m.media_key where m.post_id = p.id)")[0][0], orphans=len(orphans(url)), dangling=len(dangling(url)))
GO = "() => document.querySelector('[data-songs-go]').click()"
def until(pgs, secs=150, each=None):
    """Every line each page says until all rest: [[...], ...]"""
    outs, end = [[] for _ in pgs], time.time() + secs
    while time.time() < end:
        for p, o in zip(pgs, outs):
            v = p.evaluate(SAID)
            if not o or o[-1] != v: o.append(v)
        if each: each(outs)
        if all(p.evaluate("() => { const b = document.querySelector('[data-songs-go]'); return !b || !b.hasAttribute('aria-disabled'); }") for p in pgs): break
        time.sleep(.03)
    for p, o in zip(pgs, outs):
        v = p.evaluate(SAID); o[-1] != v and o.append(v)
    return outs
short = lambda o: o if len(o) < 7 else o[:2] + ["..."] + o[-3:]
with sync_playwright() as pw:
    br = pw.chromium.launch()
    for scene in sys.argv[1].split(","):
        url = copydb(); s = serve(CHANGE, url, port, SKRIBL_TRUSTED_PROXIES=1); print("==", scene, truth(url), flush=True)
        sids = [r[0] for r in q(url, "select public_id from skribl_posts")]; pg = see(br, s, boss); pg.goto(s.base + "/running"); STOP, codes = threading.Event(), collections.Counter(); T = []
        if scene == "crowd":
            def someone(h, n):
                rnd = random.Random(f"{h} {n}"); mine = [r[0] for r in q(url, "select p.public_id from social_posts p join social_people a on a.id = p.person_id where a.handle = %s and p.skribl_id is not null", h)]
                while not STOP.is_set():
                    what = rnd.choice(["play", "play", "post", "change", "back"]); w = P[h]
                    if what == "play": r = NOBODY.get(s, f"/api/skribls/{rnd.choice(sids)}", far())[0]
                    if what == "post": r = w.post(s, "/posts", {"words": "now", "payload": drawing(rnd.random(), 120, music=tune(wav(rnd.random(), 200_000)))})[0]
                    if what == "change" and mine: r = w.post(s, f"/p/{rnd.choice(mine)}/edit", {"payload": drawing(rnd.random(), 120, music=tune(wav(rnd.randrange(9), 200_000)) if rnd.random() < .6 else None)})[0]
                    if what == "back" and len(mine) > 20: r = w.post(s, f"/p/{mine.pop(rnd.randrange(len(mine)))}/delete", {})[0]
                    codes[what, r] += 1; time.sleep(rnd.uniform(0, .2))
            T = [threading.Thread(target=someone, args=(h, 0)) for h in ("juno", "ana", "ben", "cleo", "dot")]; [t.start() for t in T]; pg.evaluate(GO); o = until([pg])[0]; t_ = truth(url); STOP.set(); [t.join() for t in T]
            print("   ", *short(o), sep="\n      "); print("    so:", t_, dict(codes)); pg.reload(); print("    opened again:", pg.evaluate(SAID), pg.evaluate(ROOM))
        if scene == "tabs":
            p2 = see(br, s, boss); p2.goto(s.base + "/running"); pg.evaluate(GO); time.sleep(.6); p2.evaluate(GO); a, b_ = until([pg, p2]); print("    one:", *short(a), sep="\n      "); print("    the other:", *short(b_), sep="\n      "); print("    so:", truth(url)); pg.reload(); print("    opened again:", pg.evaluate(SAID))
        if scene in ("killed", "pgkilled"):
            pays = dict(q(url, "select public_id, md5(payload_json::text) from skribl_posts where not has_audio"))
            def cut(when):
                done = [False]
                def each(outs):
                    last = outs[0][-1]
                    if not done[0] and when in (last[0] or "") + (last[1] or ""):
                        done[0] = True; time.sleep(.35)
                        if scene == "killed": s.stop(9)
                        else: q(url, "select pg_terminate_backend(pid) from pg_stat_activity where datname = current_database() and pid <> pg_backend_pid()")
                return each
            for when in ("Moved ", "Giving back"):
                pg.evaluate(GO); o = until([pg], each=cut(when))[0]; print(f"    cut at '{when.strip()}':", *short(o), sep="\n      "); print("    so:", truth(url), flush=True)
                if scene == "killed": s = serve(CHANGE, url, port, SKRIBL_TRUSTED_PROXIES=1)
            if pg.evaluate("() => !!document.querySelector('[data-songs-go]')"): pg.evaluate(GO); o = until([pg])[0]; print("    pressed on:", *short(o), sep="\n      ")
            now = dict(q(url, "select public_id, md5(payload_json::text) from skribl_posts where not has_audio")); print("    so:", truth(url), "; those without a song the same to the letter:", now == pays)
        if scene == "out":
            did = [False]
            def each(outs):
                if not did[0] and "Moved" in (outs[0][-1][0] or ""): did[0] = True; q(url, "update social_people set session_gen = session_gen + 1 where handle = 'boss'")
            pg.evaluate(GO); o = until([pg], each=each)[0]; print("   ", *short(o), sep="\n      "); print("    so:", truth(url))
        if scene == "care":
            hold = []
            def each(outs):
                if not hold and "Giving back" in (outs[0][-1][1] or ""): time.sleep(.3); c = psycopg.connect(url); c.execute("lock table skribl_posts in share update exclusive mode"); hold.append(c)
            pg.evaluate(GO); t = time.time(); o = until([pg], each=each)[0]; print("   ", *short(o), sep="\n      "); print(f"    so, after {time.time() - t:.0f} s:", truth(url)); hold and hold[0].rollback(); pg.evaluate(GO); o = until([pg])[0]; print("    let go, pressed:", *short(o), sep="\n      "); print("    so:", truth(url))
        STOP.set(); pg.context.close(); s.stop(); dropdb(url)
    br.close()
print("errors on the page:", ERR)
