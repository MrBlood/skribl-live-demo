"""The page on a small site: twelve songs of 1.1 MB, all moved, and too little left empty for the room to be given (under 20 MB): what it says, and what is so. Then two tabs on the day's site, the second pressed while the first gives the room back."""
from pagelib import *
with sync_playwright() as pw:
    br = pw.chromium.launch(); url = newdb("small"); migrate(LIVE, url); a = serve(LIVE, url, port + 1); P2 = people(LIVE, url, ["boss", "juno"], admin=["boss"])
    for i in range(12): newpost(a, P2["juno"], drawing(i, 120, music=tune(wav(f"s {i}", 1_100_000))), "x")
    a.stop(); s = serve(CHANGE, url, port); pg = see(br, s, P2["boss"]); pg.goto(s.base + "/running"); print("a small site:", pg.evaluate(SAID), pg.evaluate(ROOM), sizes(url)); r = tap(pg); print("   pressed:", *r, sep="\n      "); print("   the card:", pg.evaluate(ROOM), sizes(url)); pg.reload(); print("   opened again:", pg.evaluate(SAID)); s.stop(); dropdb(url)
    if os.environ.get('ONLYSMALL'): br.close(); sys.exit()
    url = copydb(); s = serve(CHANGE, url, port); x, y = see(br, s, boss), see(br, s, boss); x.goto(s.base + "/running"); y.goto(s.base + "/running"); print("two tabs, the second pressed as the first gives the room back:")
    go = "() => document.querySelector('[data-songs-go]').click()"; x.evaluate(go); A, B, pressed, end = [], [], False, time.time() + 90
    while time.time() < end:
        for pg_, o in ((x, A), (y, B)):
            v = pg_.evaluate(SAID)
            if not o or o[-1] != v: o.append(v)
        if not pressed and "Giving back" in (A[-1][1] or ""): y.evaluate(go); pressed = True
        if pressed and all(o[-1][2] in (None, "Give it back", "Try again", "Go on") for o in (A, B)): break
        time.sleep(.05)
    print("   one:", *A, sep="\n      "); print("   the other:", *B, sep="\n      "); print("   ", sizes(url)); s.stop(); dropdb(url); br.close()
print("errors", ERR)
