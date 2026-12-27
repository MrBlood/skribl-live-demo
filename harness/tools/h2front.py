"""HTTP/2 in front of a local server, to measure an editor's first open as phones get it (FUTURE.md 6af, 18b).

Phones reach Blooby over HTTP/2 (Cloudflare), one connection for every file;
the local server speaks HTTP/1.1, where 130 files queue six at a time. This
front speaks HTTP/2 with TLS and passes everything to the local server, and
can rewrite an editor's page (/skribl-pad, /flip) to load its deferred
scripts in fewer files, as M1's measures did (DECISIONS.md, "M1, measured on
three phones"):

    MODE=0  everything as it is
    MODE=1  the deferred scripts as one file
    MODE=2  two: what both editors load, and the editor's own
    MODE=3  CHUNKS files (8), in order
    MODE=4  drawing first: what drawing needs in 8 files, the LATER pieces in
            one more fetched by a loader once the rest has run. The pieces are
            NOT wired to plug themselves in: it says what drawing first buys,
            not that it works (on Nov 8 the same move broke 7 of 10 features).

Scripts with data- attributes (they read their own tag) and async ones stay as
they are. Joining goes through joinscripts.js, so each file still behaves as
its own script. A measuring rig only: nothing ships joined.

    python3 -m venv /tmp/h2v && /tmp/h2v/bin/pip install hypercorn httpx
    npm install --prefix /tmp/h2js acorn magic-string    # for MODE 1 to 4
    openssl req -x509 -newkey rsa:2048 -nodes -keyout /tmp/k.pem -out /tmp/c.pem -days 2 -subj /CN=localhost
    cd harness/tools && MODE=3 UP=http://127.0.0.1:5001 NODE_PATH=/tmp/h2js/node_modules \\
        /tmp/h2v/bin/hypercorn --certfile /tmp/c.pem --keyfile /tmp/k.pem -b 127.0.0.1:5443 h2front:app
    PROFILE=slow python3 harness/tools/firstopen.py https://127.0.0.1:5443 5

Bundles are made on the first ask of each page and kept for the front's life;
restart it after a change to the editors.

OPENED AGAIN, not only the first time: Chrome keeps nothing it was sent under a
certificate it does not trust, so a second open through this front read as slow
as the first until the browser was told to take this one certificate for good
(Dec 26): launch it with --ignore-certificate-errors-spki-list=<the hash
harness/tools/firstline.py prints how to make>.
"""
import gzip
import hashlib
import os
import re
import subprocess
import tempfile

import httpx

UP = os.environ.get("UP", "http://127.0.0.1:5001")
MODE = int(os.environ.get("MODE", "0"))
CHUNKS = int(os.environ.get("CHUNKS", "8"))
HERE = os.path.dirname(os.path.abspath(__file__))
JOIN = os.path.join(HERE, "joinscripts.js")
TAG = re.compile(r'<script src="([^"]+)"((?:\s+defer)?)></script>')
# Drawing first's later pieces, by file name (Dec 20). lib/audioloop.js and
# lib/photofit.js are not among them: app.js and flip.js call them as they start.
LATER = set("""mp4export videorecord exportcredit editor_export postsheet wrappaper editor_post posted
postedcard postedaudio sharecard report musicdrawer musictimeline musicrestart musicears songtext looptrim
editor_music audiosession helpsearch helplearn learncard ask drawalong book textwrite editor_text watercolor
recolor recolorplay eyedropper editor_photo photoblur mediatabs media_validation recoverykey""".split())

client = httpx.AsyncClient(base_url=UP, timeout=60)
BUNDLES, NAMES = {}, {}


def _name(src):
    return re.sub(r"\?.*", "", src).rsplit("/", 1)[-1].rsplit(".", 1)[0]


async def _join(srcs):
    d = tempfile.mkdtemp(prefix="h2front-")
    paths = []
    for i, src in enumerate(srcs):
        fp = os.path.join(d, f"{i:03d}.js")
        with open(fp, "w", encoding="utf-8") as fh:
            fh.write((await client.get(src)).text)
        paths.append(fp)
    out = os.path.join(d, "out.js")
    subprocess.run(["node", JOIN, out, *paths], check=True)
    with open(out, encoding="utf-8") as fh:
        return fh.read()


def _keep(body):
    h = hashlib.sha1(body.encode()).hexdigest()[:12]
    BUNDLES[h] = gzip.compress(body.encode(), 9)
    return f'<script src="/__bundle/{h}.js" defer></script>'


async def _rewrite(html, page):
    tags = [(m.start(), m.end(), m.group(1)) for m in TAG.finditer(html) if m.group(2).strip() == "defer"]
    if not tags:
        return html
    if page not in NAMES:
        srcs = [s for _, _, s in tags]
        later = []
        if MODE == 1:
            groups = [srcs]
        elif MODE == 2:
            other = "/flip" if not page.startswith("/flip") else "/skribl-pad"
            theirs = {_name(m.group(1)) for m in TAG.finditer((await client.get(other)).text)}
            groups = [[s for s in srcs if _name(s) in theirs], [s for s in srcs if _name(s) not in theirs]]
        else:
            first = [s for s in srcs if MODE != 4 or _name(s) not in LATER]
            later = [s for s in srcs if s not in first]
            k = -(-len(first) // CHUNKS)
            groups = [first[i:i + k] for i in range(0, len(first), k)]
        names = [_keep(await _join(g)) for g in groups if g]
        if later:
            lh = _keep(await _join(later)).split("/__bundle/")[1].split(".js")[0]
            names.append(_keep("(function(){var s=document.createElement('script');"
                               f"s.src='/__bundle/{lh}.js';document.head.appendChild(s);}})();"))
        NAMES[page] = names
    out, last = [], 0
    for i, (a, b, _) in enumerate(tags):
        out.append(html[last:a])
        if i == 0:
            out.append("".join(NAMES[page]))
        last = b
    out.append(html[last:])
    return "".join(out)


async def app(scope, receive, send):
    if scope["type"] != "http":
        return
    path, qs = scope["path"], scope["query_string"].decode()
    if path.startswith("/__bundle/"):
        await send({"type": "http.response.start", "status": 200, "headers": [
            (b"content-type", b"text/javascript"), (b"content-encoding", b"gzip"),
            (b"cache-control", b"public, max-age=31536000, immutable")]})
        await send({"type": "http.response.body", "body": BUNDLES[path[len("/__bundle/"):-3]]})
        return
    hdrs = {k.decode(): v.decode() for k, v in scope["headers"] if k.decode() not in ("host", "connection")}
    body = b""
    while True:
        m = await receive()
        body += m.get("body", b"")
        if not m.get("more_body"):
            break
    url = path + ("?" + qs if qs else "")
    if MODE and path in ("/skribl-pad", "/flip") and scope["method"] == "GET":
        hdrs.pop("accept-encoding", None)
        r = await client.request("GET", url, headers=hdrs)
        data = gzip.compress((await _rewrite(r.text, url)).encode(), 6)
        h = [(k.encode(), v.encode()) for k, v in r.headers.multi_items()
             if k.lower() not in ("content-length", "content-encoding", "transfer-encoding", "connection")]
        h.append((b"content-encoding", b"gzip"))
        await send({"type": "http.response.start", "status": r.status_code, "headers": h})
        await send({"type": "http.response.body", "body": data})
        return
    r = await client.send(client.build_request(scope["method"], url, headers=hdrs, content=body), stream=True)
    raw = b"".join([c async for c in r.aiter_raw()])
    h = [(k.encode(), v.encode()) for k, v in r.headers.multi_items()
         if k.lower() not in ("content-length", "transfer-encoding", "connection")]
    # AS THE LIVE EDGE DOES (asked of blooby.app, Dec 26): what the server sent plain is compressed on its way (Blooby's
    # own pages; brotli there, and gzip 6 is within a few per cent of it), and what it compressed itself goes on as it is
    # (the Pad's and Flip's pages, every file).
    if (not r.headers.get("content-encoding") and len(raw) > 1024 and "gzip" in hdrs.get("accept-encoding", "")
            and r.headers.get("content-type", "").startswith(("text/", "application/json", "application/javascript", "image/svg"))):
        raw = gzip.compress(raw, 6)
        h.append((b"content-encoding", b"gzip"))
    await send({"type": "http.response.start", "status": r.status_code, "headers": h})
    await send({"type": "http.response.body", "body": raw})
