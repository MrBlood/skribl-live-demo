"""freeze.py: the practice Blooby's own pages, as files a page can carry: each with its own scripts, its own drawings, and nothing to ask of a server."""
import hashlib, json, os, pathlib, re, shutil, sys, urllib.request, urllib.parse
from bs4 import BeautifulSoup
S = pathlib.Path("/tmp/claude-0/s/719999496223/scratchpad"); BASE = os.environ.get("BASE", "http://localhost:5013"); OUT = S / "deck3/page"; SUB = os.environ.get("SUB", ""); A = OUT / "a"; P = {}
for f in (S / "touch").glob("posted-*.json"): P.update(json.loads(f.read_text()))
CK = "; ".join(f"{c['name']}={c['value']}" for c in json.load(open(S / "site2/STATE.json"))["people"]["owner"]["cookies"])
got, asked = {}, {}
def get(path, who=True):
    k = (path, who)
    if k not in asked:
        r = urllib.request.urlopen(urllib.request.Request(BASE + path, headers={"Cookie": CK, "Accept": "*/*"} if who else {"Accept": "*/*"}), timeout=30); asked[k] = (r.read(), (r.headers.get("Content-Type") or "").split(";")[0])
    return asked[k]
EXT = {"text/css": "css", "text/javascript": "js", "application/javascript": "js", "image/png": "png", "image/webp": "webp", "image/jpeg": "jpg", "image/svg+xml": "svg", "application/json": "json", "image/gif": "gif"}
def pack(j):
    """A drawing said briefly: each line its colour, then x, y, size and time as steps from the last, in tenths."""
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
def keep(path, base="", who=True):
    """A file of the site's, kept once; where it is kept."""
    u = urllib.parse.urljoin(base or "/", path)
    if u in got: return got[u]
    body, kind = get(u, who); ext = EXT.get(kind) or "bin"; got[u] = None
    if ext == "css":
        t = body.decode(); t = re.sub(r"env\(\s*safe-area-inset-bottom\s*(,[^)]*)?\)", "34px", t); t = re.sub(r"env\(\s*safe-area-inset-(top|left|right)\s*(,[^)]*)?\)", "0px", t)
        t = re.sub(r"url\((['\"]?)(/[^'\")]+)\1\)", lambda m: "url(" + keep(m.group(2), u).split("/")[-1] + ")", t); body = t.encode()
    if ext == "json": body = json.dumps(pack(json.loads(body)), separators=(",", ":")).encode()
    name = re.sub(r"[^a-z0-9]+", "-", u.split("?")[0].rsplit("/", 1)[-1].rsplit(".", 1)[0].lower()).strip("-")[:24] + "-" + hashlib.sha1(body).hexdigest()[:8] + "." + ext
    m = re.search(r"/lib/(evening|tide|still|wind|pen)\.js", u)
    if m: name = SUB + m.group(1) + ".js"; (A / name).parent.mkdir(exist_ok=True)      # (a way's file is looked for by its name; each tree's in a folder of its own)
    (A / name).write_bytes(body); got[u] = "a/" + name; return got[u]
SHIM = (S / "deck3/shim.js").read_text()
def page(name, path, edit=None, who=True, extra="", more=(), scripts=()):
    """One of its pages. `edit(soup)` takes out what the scene is not about; `more`: addresses its scripts will ask for."""
    html = get(path, who)[0].decode(); s = BeautifulSoup(html, "html.parser"); M = {}
    if edit: edit(s)
    for e in s.select("link[rel=manifest], link[rel=preload], link[rel=modulepreload], link[rel=canonical], link[rel~=icon], link[rel=apple-touch-icon], meta[http-equiv], noscript, base, script[type='application/ld+json'], script[type=speculationrules]"): e.decompose()
    for e in s.select("meta[property^='og:'], meta[name^='twitter:'], meta[name=description]"): e.decompose()
    for e in s.find_all(["img", "script", "source", "link", "video", "audio"]):
        for a in ("src", "href", "poster"):
            v = e.get(a)
            if v and v.startswith("/"): e[a] = keep(v, path, who)
        for a in ("srcset", "nonce", "integrity", "crossorigin", "loading"):
            if a in e.attrs: del e[a]
    # what a script fetches by an attribute of its own tag
    for e in s.find_all(True):
        for a, v in list(e.attrs.items()):
            if isinstance(v, str) and a.startswith("data-") and re.search(r"/(static/skribl|social/static)/[^ \"']+\.(js|css|json)", v): e[a] = re.sub(r"/(static/skribl|social/static)/[^ \"'}]+", lambda m: keep(m.group(0), path, who), v)
    for e in s.select("[data-skribl-id]"):
        i = e["data-skribl-id"]; api = e.get("data-skribl-api")
        if api: M[f"{api}/{i}"] = keep(f"{api}/{i}", path, who)
        w = e.get("data-skribl-wrap")
        if w and w != "null":
            w = json.loads(w)
            for k, v in w.items():
                if isinstance(v, str) and v.startswith("/"): M[v] = keep(v, path, who); w[k] = M[v]
            e["data-skribl-wrap"] = json.dumps(w)
    for t in s.select("[data-skribl-two]"): M[t["data-skribl-two"]] = keep(t["data-skribl-two"], path, who)
    for t in s.select("[data-skribl-name]"): M[t["data-skribl-name"]] = keep(t["data-skribl-name"], path, who)
    for v in more: M[v] = keep(v, path, who)
    for e in s.find_all("script"):
        if not e.get("src") and e.string and (e.get("type") or "text/javascript") in ("text/javascript", "module", ""):
            b = e.string.encode(); n = "i-" + hashlib.sha1(b).hexdigest()[:8] + ".js"; (A / n).write_bytes(b); e.string = ""; e["src"] = "a/" + n
            for a in ("nonce",): e.attrs.pop(a, None)
    for f in scripts: (A / f).write_text((S / "deck3" / f).read_text()); s.body.append(s.new_tag("script", src="a/" + f))
    head = s.head; n = "shim-" + name + ".js"; (A / n).write_text(SHIM.replace("__FILES__", json.dumps(M)).replace("__NAME__", json.dumps(name))); t = s.new_tag("script", src="a/" + n); head.insert(0, t)
    st = s.new_tag("style"); st.string = "html,body,html *{-webkit-text-size-adjust:100%!important;text-size-adjust:100%!important}html.is-app body{overscroll-behavior:auto!important}html,body{scrollbar-width:none}::-webkit-scrollbar{display:none}" + extra; head.append(st)
    (OUT / f"{name}.html").write_text(str(s)); print(name, len(str(s)) // 1024, "KB,", len(M), "answers", flush=True)
