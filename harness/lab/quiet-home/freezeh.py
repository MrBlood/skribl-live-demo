"""freezeh.py: the practice Blooby's Home, as files a page can carry, three ways: as it is, quiet under the drawing, quiet on it. (After harness/lab/nib/freeze.py.)"""
import hashlib, json, os, pathlib, re, shutil, sys, urllib.request, urllib.parse
from bs4 import BeautifulSoup
S = pathlib.Path("/tmp/claude-0/s/687834978695/scratchpad"); H = S / "qh"; BASE = "http://localhost:5012"; OUT = S / "qpage"; A = OUT / "a"
shutil.rmtree(OUT, ignore_errors=True); A.mkdir(parents=True)
CK = "; ".join(f"{c['name']}={c['value']}" for c in json.load(open(S / "practice_q/STATE.json"))["people"]["owner"]["cookies"])
got, asked = {}, {}
def get(path):
    if path not in asked:
        r = urllib.request.urlopen(urllib.request.Request(BASE + path, headers={"Cookie": CK, "Accept": "*/*"}), timeout=30); asked[path] = (r.read(), (r.headers.get("Content-Type") or "").split(";")[0])
    return asked[path]
EXT = {"text/css": "css", "text/javascript": "js", "application/javascript": "js", "image/png": "png", "image/webp": "webp", "image/jpeg": "jpg", "image/svg+xml": "svg", "application/json": "json", "image/gif": "gif"}
def pack(j):
    """A drawing said briefly: each line its color, then x, y, size and time as steps from the last, in tenths."""
    d = j.get("skribl") or j
    for f in d.get("frames") or []:
        S_, out, cur = f.get("strokes") or [], [], None
        for p in S_:
            if p.get("start") or cur is None:
                cur = [{k: v for k, v in p.items() if k not in ("x", "y", "size", "t", "start", "p")}, []]; out.append(cur); was = [0, 0, 0, 0]
            v = [round(p["x"] * 10), round(p["y"] * 10), round(p["size"] * 100), round(p["t"])]; cur[1] += [a - b for a, b in zip(v, was)]; was = v
        f["strokes"] = []; f["_s"] = out
    if d.get("frames") and "strokes" in d and d["strokes"]: d["strokes"] = []
    return j
def keep(path, base=""):
    u = urllib.parse.urljoin(base or "/", path)
    if u in got: return got[u]
    body, kind = get(u); ext = EXT.get(kind) or "bin"; got[u] = None
    if ext == "css":
        t = body.decode(); t = re.sub(r"env\(\s*safe-area-inset-(bottom|top|left|right)\s*(,[^)]*)?\)", "0px", t)
        t = re.sub(r"url\((['\"]?)(/[^'\")]+)\1\)", lambda m: "url(" + keep(m.group(2), u).split("/")[-1] + ")", t); body = t.encode()
    if ext == "png" and len(body) > 60_000:
        import io; from PIL import Image; im = Image.open(io.BytesIO(body)).convert("RGB"); b = io.BytesIO(); im.thumbnail((1200, 1200)); im.save(b, "WEBP", quality=88, method=6); body, ext = b.getvalue(), "webp"
    if ext == "json": body = json.dumps(pack(json.loads(body)), separators=(",", ":")).encode()
    name = re.sub(r"[^a-z0-9]+", "-", u.split("?")[0].rsplit("/", 1)[-1].rsplit(".", 1)[0].lower()).strip("-")[:24] + "-" + hashlib.sha1(body).hexdigest()[:8] + "." + ext
    (A / name).write_bytes(body); got[u] = "a/" + name; return got[u]
SHIM = (H / "shim.js").read_text()
def page(name, path, edit, way):
    s = BeautifulSoup(get(path)[0].decode(), "html.parser"); M = {}; edit(s)
    for e in s.select("link[rel=manifest], link[rel=preload], link[rel=modulepreload], link[rel=canonical], link[rel~=icon], link[rel=apple-touch-icon], meta[http-equiv], noscript, base, script[type='application/ld+json'], script[type=speculationrules]"): e.decompose()
    for e in s.select("meta[property^='og:'], meta[name^='twitter:'], meta[name=description]"): e.decompose()
    for e in s.find_all(["img", "script", "source", "link", "video", "audio"]):
        for a in ("src", "href", "poster"):
            v = e.get(a)
            if v and v.startswith("/"): e[a] = keep(v, path)
        for a in ("srcset", "nonce", "integrity", "crossorigin", "loading"):
            if a in e.attrs: del e[a]
    for e in s.find_all(True):
        for a, v in list(e.attrs.items()):
            if isinstance(v, str) and a.startswith("data-") and re.search(r"/(static/skribl|social/static)/[^ \"']+\.(js|css|json)", v): e[a] = re.sub(r"/(static/skribl|social/static)/[^ \"'}]+", lambda m: keep(m.group(0), path), v)
    for e in s.select("[data-skribl-id]"):
        i = e["data-skribl-id"]; api = e.get("data-skribl-api")
        if api: M[f"{api}/{i}"] = keep(f"{api}/{i}", path)
    for t in s.select("[data-skribl-two]"): M[t["data-skribl-two"]] = keep(t["data-skribl-two"], path)
    for t in s.select("[data-skribl-name]"): M[t["data-skribl-name"]] = keep(t["data-skribl-name"], path)
    for e in s.find_all("script"):
        if not e.get("src") and e.string and (e.get("type") or "text/javascript") in ("text/javascript", "module", ""):
            b = e.string.encode(); n = "i-" + hashlib.sha1(b).hexdigest()[:8] + ".js"; (A / n).write_bytes(b); e.string = ""; e["src"] = "a/" + n; e.attrs.pop("nonce", None)
    head = s.head; n = "shim-" + name + ".js"; (A / n).write_text(SHIM.replace("__FILES__", json.dumps(M)).replace("__NAME__", json.dumps(name)).replace("__WAY__", json.dumps(way))); head.insert(0, s.new_tag("script", src="a/" + n))
    st = s.new_tag("style"); st.string = "html,body,html *{-webkit-text-size-adjust:100%!important;text-size-adjust:100%!important}html,body{scrollbar-width:none}::-webkit-scrollbar{display:none}"; head.append(st)
    if way:
        for f in ("quietcard.css", "quietcard.js"): (A / f).write_text((H / f).read_text())
        head.append(s.new_tag("link", rel="stylesheet", href="a/quietcard.css")); s.body.append(s.new_tag("script", src="a/quietcard.js"))
    (OUT / f"{name}.html").write_text(str(s)); print(name, len(str(s)) // 1024, "KB,", len(M), "drawings", flush=True)
KEEP = [k for k in json.load(open(H / "order.json"))]
def edit(s):
    for e in s.select("script[src*='splash'], script[src*='push.js'], script[src*='letters.js'], .splash"): e.decompose()
    for e in s.select("[data-more]"): del e["data-more"]
    cards = {c.get("data-post"): c for c in s.select(".post-card")}
    last = None
    for k, c in list(cards.items()):
        if k not in KEEP: c.extract()
    host = next(iter(c for k, c in cards.items() if k in KEEP)).parent
    for k in KEEP: host.append(cards[k].extract())
if __name__ == "__main__":
    for name, way in (("now", ""), ("under", "under"), ("on", "on")): page(name, "/", edit, way)
    for f in ("index.html", "deck.js"): (H / f).exists() and shutil.copy(H / f, OUT / f)
    print(sum(f.stat().st_size for f in OUT.rglob("*") if f.is_file()) // 1000, "KB in", sum(1 for f in OUT.rglob("*") if f.is_file()), "files")
