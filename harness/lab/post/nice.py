"""nice.py TREE FOLDER OUT: three posts worth looking at, each made in Make by the person whose it is (their own drawing opened, words written on its back, the sheet); prints their addresses"""
import json, sys, copy
TREE, FOLDER, OUT = sys.argv[1:4]
sys.path[:0] = [TREE + "/harness", TREE + "/harness/tools"]
from playwright.sync_api import sync_playwright
base = json.load(open(FOLDER + "/site.json"))["base"]; state = json.load(open(FOLDER + "/STATE.json"))
import sqlite3, glob
db = sqlite3.connect(glob.glob(FOLDER + "/**/*.db", recursive=True)[0])
def art(like):
    p = json.loads(db.execute("select s.payload_json from social_posts p join skribl_posts s on s.public_id=p.skribl_id where p.words like ? order by p.id limit 1", (like,)).fetchone()[0])
    for k in ("thumbnail", "thumbnailSmall", "wrap", "bloob"): p.pop(k, None)
    return p
def tall(p, w=531, h=944, k=.62, dx=8, dy=470):
    p = copy.deepcopy(p); p["canvasSize"] = {"cssWidth": w, "cssHeight": h}
    for f in p["frames"]:
        for q in f.get("strokes", []):
            q["x"] = q["x"] * k + dx; q["y"] = q["y"] * k + dy
            if "size" in q: q["size"] = q["size"] * .8
    return p
POEM = "Moss asleep on the warm stone,\nno one told him\nthe world was his.\n\nHe had it already."
SONG = "The river came down in the night\nand left its shoes by the door,\nit had nowhere to be until light\nand nothing it was looking for.\n\nSo stay, said the lamp to the rain,\nthere is bread, there is honey,\na chair,\nand the rain wrote its name\non the pane\nand the name was the name\nof the air.\n\nThe morning came in without shoes,\nit sat at the end of the bed,\nit said it had plenty to lose\nand lost it, and laughed, instead."
JOBS = [("theo", art("Our cat%"), POEM, None, "Moss", "all"), ("mira", tall(art("A snail, slowly%")), SONG, None, "The slow one", "all"),
        ("juno", art("My first one here%"), "Be slow.\nBe kind.\nBe here.", {"style": "blooby", "align": "center", "size": .11}, "Three things", "all")]
out = {}
with sync_playwright() as p:
    b = p.chromium.launch()
    for who, pay, text, look, title, whom in JOBS:
        ctx = b.new_context(viewport={"width": 1280, "height": 860}); ctx.add_cookies(state["people"][who]["cookies"]); pg = ctx.new_page()
        pg.on("pageerror", lambda e: print("PAGEERROR", str(e)[:300], file=sys.stderr))
        pg.add_init_script("try { localStorage.setItem('skribl.hello.v1', '1'); sessionStorage.setItem('blooby.splash.launch', '1'); } catch (e) {}")
        pg.goto(base + "/explore"); pg.wait_for_function("() => !!window.SocialComposer")
        pg.evaluate("() => SocialComposer.open(null)"); pg.click('[data-compose-open="pad"]'); pg.wait_for_selector("#composePad.is-ready", timeout=40000)
        fr = pg.query_selector("#composePad .facepad-frame").content_frame(); pg.wait_for_timeout(700)
        fr.evaluate("(p) => loadSkribl(p)", pay); pg.wait_for_timeout(1200)
        fr.click('#modeTab [data-side="bloob"]'); fr.wait_for_function("() => window.SkriblSides && SkriblSides.side() === 'bloob' && !SkriblSides.moving()", timeout=20000)
        fr.evaluate("() => SkriblSides.words.start()"); pg.keyboard.insert_text(text); pg.wait_for_timeout(300)
        if look: fr.evaluate("(l) => { SkriblSides.words.look(l); }", look); pg.wait_for_timeout(900)
        fr.evaluate("() => document.getElementById('postBtn').click()"); fr.wait_for_selector("#postOverlay.open"); pg.wait_for_timeout(500)
        fr.fill("#postTitleInput", title)
        if whom == "me": fr.click('#postItsBloobSeg [data-who="me"]')
        fr.evaluate("() => document.getElementById('postSubmitBtn').click()"); pg.wait_for_url("**/p/*", timeout=30000)
        out[who] = pg.url.split("/p/")[1].split("?")[0]; ctx.close()
    b.close()
json.dump(out, open(OUT, "w")); print(json.dumps(out))
