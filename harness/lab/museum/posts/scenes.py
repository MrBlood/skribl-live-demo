"""scenes.py [names]: every scene's page"""
import sys, shutil
from freeze import *
ONLY = set(sys.argv[1:])
if not ONLY and OUT.exists(): shutil.rmtree(OUT)
A.mkdir(parents=True, exist_ok=True)
_pool = {}
def pool():
    """Every card Home has for the owner: its own page's and the ones it brings as it is scrolled."""
    if not _pool:
        s = BeautifulSoup(get("/")[0], "html.parser"); f = s.select_one("[data-more]"); nb = s.select_one("[data-feed-next]"); nxt = nb and nb.get("data-feed-next"); more = f and f["data-more"]
        for i in range(6):
            for c in s.select(".post-card[data-post]"): _pool.setdefault(c["data-post"], str(c))
            if not nxt: break
            j = json.loads(get(more + ("&" if "?" in more else "?") + "before=" + urllib.parse.quote(nxt))[0]); s = BeautifulSoup(j["html"], "html.parser"); nxt = j.get("next")
    return _pool
def feed(*ids):
    def edit(s):
        C = pool(); miss = [i for i in ids if P[i] not in C]; assert not miss, (miss, len(C))
        first = s.select_one(".post-card[data-post]"); box = first.parent; keep_ = [BeautifulSoup(C[P[i]], "html.parser").find(class_="post-card") for i in ids]
        for e in s.select(".post-card"): e.decompose()
        at = 0
        for e in keep_: box.insert(at, e); at += 1
        for e in s.select("[data-feed-next]"): e.decompose()
    return edit
def do(n, *a, **k):
    if not ONLY or n in ONLY: page(n, *a, **k)
H = "/?show=everyone"
do("home", "/", feed("house", "coffee", "cat", "jellyfish", "flip-wave"))
do("photo", f"/p/{P['coffee']}")
do("long", "/", feed("oak", "mirror", "footballer"))
do("bare", "/", feed("bare", "coffee", "jellyfish"))
do("tall", f"/p/{P['kite']}")
do("full", f"/p/{P['kite']}", scripts=["full.js"])
do("wrapped", f"/p/{P['wrapped']}")
def first(s):
    feed("cloud", "oak", "cat")(s); e = BeautifulSoup(get("/you/edit")[0], "html.parser"); s.body.append(e.select_one("#signSheet").extract()); u = e.select_one("script[src*='sign.js']")["src"]; s.select_one("script[src*='posts.js']").insert_before(s.new_tag("script", src=u, defer=""))
do("first", "/", first, scripts=["first.js"])
import sqlite3
sid = lambda i: sqlite3.connect(S / "site/site.db").execute("select skribl_id from social_posts where public_id = ?", (P[i],)).fetchone()[0]
do("link", "/s/" + sid("house"), who=False, more=[f"/api/skribls/{sid('house')}"])
do("change", "/you/edit")
do("unsigned", "/", feed("pug", "snail", "kite"))
do("meet", "/", feed("cat", "mirror", "house"))
def slides(*ids):
    def edit(s):
        cards = {}
        for e in s.select(".wt-slide"):
            c = e.select_one(".post-card[data-post]")
            if c: cards[c["data-post"]] = e
        f = s.select_one("[data-watch]"); nxt = f["data-next"]
        while nxt:
            j = json.loads(get(f["data-more"] + "?show=following&before=" + urllib.parse.quote(nxt))[0]); nxt = j.get("next")
            for e in BeautifulSoup(j["html"], "html.parser").select(".wt-slide"):
                c = e.select_one(".post-card[data-post]")
                if c: cards.setdefault(c["data-post"], e)
        want = [P[i] for i in ids]; miss = [i for i in ids if P[i] not in cards]; assert not miss, (miss, len(cards)); box = f; ks = [cards[w].extract() for w in want]
        for e in s.select(".wt-slide .post-card"): (e.find_parent(class_="wt-slide") or e).decompose()
        for i, e in enumerate(ks): box.insert(i, e)
        box["data-next"] = ""
        for e in s.select("[data-wt-last]"): e.attrs.pop("hidden", None)
    return edit
do("toob", "/bloobtoob", slides("coffee", "kite", "flip-wave", "house"))
from PIL import Image
for t in ("light", "dark"): Image.open(S / f"look/post-{t}.png").convert("RGB").save(A / f"post-{t}.webp", quality=88, method=6)
sys.path.insert(0, "/home/user/skribl-live-demo"); from social import signature as sg
mk = lambda hand: (lambda L: sg.mark([[(x * sg.CAP, -y * sg.CAP, 6.6) for x, y in r] for r in L], slant=-.06, own=False))(sg._laid("Sam", hand)[0])
(OUT / "marks.js").write_text("/* Sam's name in each of the hands Text has. */\nconst SAM = " + json.dumps({h: mk(h) for h in ("skribl", "script")}, separators=(",", ":")) + ";\n")
for f in ("index.html", "deck.js"): shutil.copy(S / "deck/src" / f, OUT / f)
n = sum(f.stat().st_size for f in OUT.rglob("*") if f.is_file()); print("files", sum(1 for f in OUT.rglob("*") if f.is_file()), round(n / 1e6, 1), "MB; biggest", sorted(((f.stat().st_size // 1024, f.name) for f in OUT.rglob("*") if f.is_file()), reverse=True)[:6])
