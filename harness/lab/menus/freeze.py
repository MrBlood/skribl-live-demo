"""freeze.py: Blooby's own pages, as files a page can carry: each with its own scripts and nothing to ask of a server."""
import hashlib, json, os, pathlib, re, sys, urllib.request, urllib.parse, urllib.error
from bs4 import BeautifulSoup
S = pathlib.Path("/tmp/claude-0/s/327586703794/scratchpad"); OUT = S / "mk/page"; A = OUT / "a"; A.mkdir(parents=True, exist_ok=True)
CK = "; ".join(f"{c['name']}={c['value']}" for c in json.load(open(S / "owner_ck.json"))["phone"]) + "; social_try_names=names"
UA = "Mozilla/5.0 (iPhone; CPU iPhone OS 26_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/26.5 Mobile/15E148"
EXT = {"text/css": "css", "text/javascript": "js", "application/javascript": "js", "image/png": "png", "image/webp": "webp", "image/jpeg": "jpg", "image/svg+xml": "svg", "application/json": "json", "font/woff2": "woff2", "audio/mpeg": "mp3"}
SHIM = (S / "mk/shim.js").read_text()
class Site:
    def __init__(s, base): s.base, s.got, s.miss = base, {}, []
    def get(s, path):
        r = urllib.request.urlopen(urllib.request.Request(s.base + path, headers={"Cookie": CK, "User-Agent": UA, "Accept": "*/*"}), timeout=30); return r.read(), (r.headers.get("Content-Type") or "").split(";")[0]
    def keep(s, path, near="/"):
        u = urllib.parse.urljoin(near, path)
        if u in s.got: return s.got[u]
        s.got[u] = path
        try: body, kind = s.get(u)
        except urllib.error.HTTPError as e: s.miss.append((u, e.code)); return path
        ext = EXT.get(kind) or (u.split("?")[0].rsplit(".", 1)[-1] if "." in u.split("/")[-1] else "bin")
        if ext == "css":
            t = body.decode(); t = re.sub(r"env\(\s*safe-area-inset-bottom\s*(,[^)]*)?\)", "34px", t); t = re.sub(r"env\(\s*safe-area-inset-(top|left|right)\s*(,[^)]*)?\)", "0px", t)
            t = re.sub(r"url\((['\"]?)(?!data:|#)([^'\")]+)\1\)", lambda m: "url(" + s.keep(m.group(2), u).split("/")[-1] + ")", t); body = t.encode()
        if ext == "js": body = s.within(body.decode(), "").encode()
        name = re.sub(r"[^a-z0-9]+", "-", u.split("?")[0].rsplit("/", 1)[-1].rsplit(".", 1)[0].lower()).strip("-")[:24] + "-" + hashlib.sha1(body).hexdigest()[:8] + "." + ext
        # (a script keeps its own name, in a folder of its own: some are found by it)
        if ext == "js": name = hashlib.sha1(body).hexdigest()[:8] + ("/lib/" if "/lib/" in u else "/") + u.split("?")[0].rsplit("/", 1)[-1]; (A / name).parent.mkdir(parents=True, exist_ok=True)
        (A / name).write_bytes(body); s.got[u] = "a/" + name; return s.got[u]
    def within(s, t, pre="a/"):
        """every file of the site's that some text names whole, by its own address"""
        return re.sub(r"/(static/skribl|social/static)/(?!help/|how/)[A-Za-z0-9_./-]+\.(?:json|js|css|png|webp|svg|jpg|woff2|mp3|wav)(\?v=[0-9a-f]+)?", lambda m: s.keep(m.group(0)) if s.keep(m.group(0)).startswith("a/") else m.group(0), t)
    def page(s, name, path, go=None, edit=None, extra="", scripts=(), files=None):
        html = s.get(path)[0].decode(); p = BeautifulSoup(html, "html.parser")
        if edit: edit(p)
        for e in p.select("link[rel=manifest], link[rel=preload], link[rel=modulepreload], link[rel=canonical], link[rel~=icon], link[rel=apple-touch-icon], meta[http-equiv], noscript, base, script[type='application/ld+json'], script[type=speculationrules], meta[property^='og:'], meta[name^='twitter:'], meta[name=description], meta[name=social-push]"): e.decompose()
        for e in p.find_all(True):
            for a in ("srcset", "nonce", "integrity", "crossorigin"):
                if a in e.attrs: del e[a]
            for a, v in list(e.attrs.items()):
                if isinstance(v, str) and ("/static/skribl/" in v or "/social/static/" in v): e[a] = s.within(v)
                elif a in ("src", "poster") and isinstance(v, str) and v.startswith("/"): e[a] = s.keep(v)
        for e in p.find_all("script"):
            if not e.get("src") and e.string and (e.get("type") or "text/javascript") in ("text/javascript", "module", ""):
                b = s.within(e.string).encode(); n = "i-" + hashlib.sha1(b).hexdigest()[:8] + ".js"; (A / n).write_bytes(b); e.string = ""; e["src"] = "a/" + n
        for f in scripts:
            b = (S / "mk" / f).read_bytes(); n = f.rsplit(".", 1)[0] + "-" + hashlib.sha1(b).hexdigest()[:8] + ".js"; (A / n).write_bytes(b); p.body.append(p.new_tag("script", src="a/" + n, defer=""))
        # (a wrapping paper is looked for beside the script that knows them, lib/wrappaper.js: its picture and its recording)
        wp = next((f for u, f in s.got.items() if "/lib/wrappaper.js" in u), None)
        for e in p.select(".post-wrap-tile[data-paper] img[src]") if wp else []:
            for x in (".webp", ".json"):
                q = OUT / wp.rsplit("/lib/", 1)[0] / "papers" / (e.parent["data-paper"] + x); q.parent.mkdir(exist_ok=True); q.write_bytes(s.get("/static/skribl/papers/" + e.parent["data-paper"] + x)[0])
        M = {u.split("?")[0]: f for u, f in s.got.items() if isinstance(f, str) and f.startswith("a/")}; M.update(files or {})
        b = SHIM.replace("__FILES__", json.dumps(M)).replace("__GO__", json.dumps(go or {})).replace("__NAME__", json.dumps(name)).encode(); n = "shim-" + name + "-" + hashlib.sha1(b).hexdigest()[:8] + ".js"; (A / n).write_bytes(b); p.head.insert(0, p.new_tag("script", src="a/" + n))
        st = p.new_tag("style"); st.string = "html,body,html *{-webkit-text-size-adjust:100%!important;text-size-adjust:100%!important}html.is-app body{overscroll-behavior:auto!important}html,body{scrollbar-width:none}::-webkit-scrollbar{display:none}" + extra; p.head.append(st)
        (OUT / f"{name}.html").write_text(str(p)); print(name, len(str(p)) // 1024, "KB; could not have:", s.miss, flush=True)
