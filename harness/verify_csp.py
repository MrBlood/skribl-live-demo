"""A real Content-Security-Policy, now that nothing off-origin is loaded.

CSP was deferred for as long as gifenc/mp4-muxer came from jsdelivr: any workable
policy needed a third-party script-src, and the CDN loaders were themselves inline
<script type="module"> blocks. Vendoring both (v103/v104) removed the last
off-origin script and the last inline module, so script-src can now be strict.

This suite tests three separate things, because "the header is present" is the
weakest possible claim:
  1. SHAPE      — the policy says what we think it says.
  2. ENFORCED   — an un-nonced inline script is actually BLOCKED (positive
                  control). A header the browser ignores would pass (1) but fail
                  this.
  3. NON-BREAKING — every surface loads with ZERO securitypolicyviolation events,
                  the nonced config scripts still execute, and the two paths most
                  likely to trip a naive policy still work: a real GIF export
                  (blob:) and fetch() against a data: URL, which app.js does to
                  load audio and which `connect-src 'self'` alone would silently
                  break.
"""
import json
import urllib.request
from playwright.sync_api import sync_playwright
from assertions import make_check
import os

BASE = os.environ.get("SKRIBL_BASE", "http://127.0.0.1:5001")

results = []
check = make_check(results)


def directives(policy):
    out = {}
    for part in policy.split(";"):
        part = part.strip()
        if part:
            bits = part.split()
            out[bits[0]] = bits[1:]
    return out


# Post a Skribl so /s/<id> can be exercised as a real page, not a 404 shell.
payload = {
    "title": "CSP probe",
    "frames": [{"strokes": [], "strokeGroups": [], "background": {"color": "#101418"},
                "photo": None, "music": None}],
    "canvasSize": {"cssWidth": 640, "cssHeight": 460},
}
req = urllib.request.Request(BASE + "/api/skribls",
                             data=json.dumps(payload).encode(),
                             headers={"Content-Type": "application/json"})
with urllib.request.urlopen(req) as r:
    api_headers = dict(r.headers)
    public_id = json.loads(r.read())["id"]

SURFACES = [("Pad", "/skribl-pad"), ("Flip", "/flip"), ("Player", f"/s/{public_id}")]

LISTEN = """
window.__csp = [];
document.addEventListener('securitypolicyviolation', e => {
    window.__csp.push(e.violatedDirective + ' <- ' + (e.blockedURI || '(inline)'));
});
"""

with sync_playwright() as p:
    br = p.chromium.launch()
    ctx = br.new_context(viewport={"width": 1280, "height": 900}, accept_downloads=True)
    ctx.add_init_script(LISTEN)

    print("\nSHAPE — the policy says what we think it says")
    resp = ctx.request.get(BASE + "/skribl-pad")
    policy = resp.headers.get("content-security-policy")
    check("Content-Security-Policy header is set (enforcing, not report-only)", bool(policy))
    d = directives(policy or "")
    check("default-src is 'self'", d.get("default-src") == ["'self'"], str(d.get("default-src")))
    check("script-src carries a nonce", any(x.startswith("'nonce-") for x in d.get("script-src", [])),
          str(d.get("script-src")))
    check("script-src has no 'unsafe-inline'", "'unsafe-inline'" not in d.get("script-src", []))
    check("no 'unsafe-eval' anywhere in the policy", "unsafe-eval" not in (policy or ""))
    check("object-src is 'none'", d.get("object-src") == ["'none'"])
    check("base-uri is locked to 'self'", d.get("base-uri") == ["'self'"])
    # The specific trap: app.js does fetch(data:...) to load audio.
    check("connect-src allows data: (audio loading depends on it)",
          "data:" in d.get("connect-src", []), str(d.get("connect-src")))
    check("media-src allows data: and blob:",
          "data:" in d.get("media-src", []) and "blob:" in d.get("media-src", [])) 
    check("img-src allows data: and blob:",
          "data:" in d.get("img-src", []) and "blob:" in d.get("img-src", []))
    # v111 (review #11): framing is now ROUTE-SPECIFIC. The editors and API are
    # locked to 'self'; only the player stays permissive, and only while
    # SKRIBL_EMBED_ORIGINS is unset. verify_review.py pins the player half.
    check("editors are no longer framable by any origin",
          d.get("frame-ancestors") == ["'self'"], str(d.get("frame-ancestors")))
    check("X-Frame-Options still absent for the same reason",
          "x-frame-options" not in {k.lower() for k in resp.headers})
    check("the API response carries the policy too",
          any(k.lower() == "content-security-policy" for k in api_headers))

    print("\nNONCE — per-request, and it matches the tag the template rendered")
    a = ctx.request.get(BASE + "/skribl-pad").headers.get("content-security-policy")
    b = ctx.request.get(BASE + "/skribl-pad").headers.get("content-security-policy")
    n_a = [x for x in directives(a)["script-src"] if x.startswith("'nonce-")][0]
    n_b = [x for x in directives(b)["script-src"] if x.startswith("'nonce-")][0]
    check("a fresh nonce is issued per request", n_a != n_b, f"{n_a[:18]}… vs {n_b[:18]}…")

    pad = ctx.new_page()
    pad_resp = pad.goto(BASE + "/skribl-pad", wait_until="load")
    header_nonce = [x for x in directives(pad_resp.headers["content-security-policy"])["script-src"]
                    if x.startswith("'nonce-")][0].split("-", 1)[1].rstrip("'")
    tag_nonce = pad.evaluate("""() => {
        const s = [...document.querySelectorAll('script')].find(s => !s.src && s.nonce);
        return s ? s.nonce : null; }""")
    check("the rendered inline <script> carries the same nonce as the header",
          tag_nonce == header_nonce, f"tag {str(tag_nonce)[:14]}… vs header {header_nonce[:14]}…")
    check("the nonced config script actually EXECUTED",
          pad.evaluate("() => window.SKRIBL_MODE") == "editor")

    print("\nENFORCED — an un-nonced inline script is blocked (positive control)")
    pad.evaluate("""() => { window.__csp = [];
        const s = document.createElement('script');
        s.textContent = 'window.__unnonced_ran = true;';
        document.head.appendChild(s); }""")
    pad.wait_for_timeout(300)
    check("a DOM-inserted inline script without the nonce does NOT run",
          pad.evaluate("() => window.__unnonced_ran") is None)
    check("and it raises a script-src violation",
          any("script-src" in v for v in pad.evaluate("() => window.__csp")),
          str(pad.evaluate("() => window.__csp")[:1]))

    print("\nNON-BREAKING — every surface loads clean under the policy")
    pages = {}
    for label, path in SURFACES:
        pg = ctx.new_page()
        errs = []
        pg.on("pageerror", lambda e, _e=errs: _e.append(str(e)))
        pg.goto(BASE + path, wait_until="load")
        pg.wait_for_timeout(1500)
        pages[label] = (pg, errs)
        v = pg.evaluate("() => window.__csp")
        check(f"{label}: zero CSP violations", not v, "; ".join(v[:3]))
        check(f"{label}: no page errors", not errs, "; ".join(errs[:2]))

    check("Player's nonced config script ran (SKRIBL_MODE set)",
          pages["Player"][0].evaluate("() => window.SKRIBL_MODE") == "player")
    # The vendored codecs are injected at export time by skriblLoadVendor()
    # rather than being <script> tags, so this now exercises the case a CSP is
    # most likely to break: a script element created AND appended by JavaScript
    # after load. `script-src 'self'` permits it by origin; a policy tightened
    # to nonces-only would not, and the failure would surface only for people
    # who export. Asking for them here is the point, not a workaround.
    _flip = pages["Flip"][0]
    _flip.evaluate("() => Promise.all([window.skriblLoadVendor('gifenc'),"
                   " window.skriblLoadVendor('mp4muxer')])")
    _flip.wait_for_timeout(400)
    check("vendored libraries still load under script-src 'self' when injected "
          "at export time",
          _flip.evaluate(
              "() => typeof (window.gifenc||{}).GIFEncoder === 'function' && !!window.Mp4Muxer"))
    check("and injecting them raised no CSP violation",
          not _flip.evaluate("() => window.__csp"),
          "; ".join((_flip.evaluate("() => window.__csp") or [])[:2]))

    print("\nNON-BREAKING — the two paths a naive policy would silently break")
    # 1. fetch() against a data: URL — exactly what app.js does to load audio.
    ok_data = pages["Pad"][0].evaluate("""async () => {
        try {
            const r = await fetch('data:audio/wav;base64,UklGRiQAAABXQVZFZm10IBAAAAABAAEARKwAAIhYAQACABAAZGF0YQAAAAA=');
            const b = await r.arrayBuffer();
            return b.byteLength > 0;
        } catch (e) { return 'THREW: ' + e.message; } }""")
    check("fetch() of a data: URL succeeds (connect-src data:)", ok_data is True, repr(ok_data))
    check("...and it raised no violation",
          not [v for v in pages["Pad"][0].evaluate("() => window.__csp") if "connect" in v])

    # 2. A real GIF export: blob: object URL + <a download>, under the policy.
    flip = pages["Flip"][0]
    for i in range(3):
        flip.evaluate("() => addFrame()")
        box = flip.locator("#pad").bounding_box()
        flip.mouse.move(box["x"] + 90 + i * 20, box["y"] + 90)
        flip.mouse.down()
        for k in range(20):
            flip.mouse.move(box["x"] + 90 + i * 20 + k * 6, box["y"] + 100 + (k % 4) * 5)
        flip.mouse.up()
    flip.evaluate("() => openExportSheet()")
    flip.wait_for_timeout(400)
    with flip.expect_download(timeout=60000) as dl:
        flip.click("#exportGif")
    raw = open(dl.value.path(), "rb").read()
    check("a real GIF still exports under CSP (blob: + download)",
          raw[:6] == b"GIF89a", f"{len(raw)} bytes")
    check("the export raised no CSP violation", not flip.evaluate("() => window.__csp"),
          "; ".join(flip.evaluate("() => window.__csp")[:2]))

    print("\nA PAGE NO BLUEPRINT ANSWERS — the standalone app's own 404 (after v330)")
    # It had Skribl's policy with an empty nonce, `'nonce-'`, which is not a
    # source: Chrome reports it as invalid, a console error on every load (found
    # on the demo's 404 at piece 1 of the site; DECISIONS, "Where things stand,
    # Nov 10").
    miss_path = "/no-such-page-" + public_id
    miss = ctx.request.get(BASE + miss_path)
    md = directives(miss.headers.get("content-security-policy") or "")
    check("a page no blueprint answers keeps a policy, and its script-src names no empty nonce",
          miss.status == 404 and md.get("script-src", [])[:1] == ["'self'"]
          and not any(x == "'nonce-'" for x in md.get("script-src", [])),
          f"{miss.status}: script-src {md.get('script-src')}")
    lost = ctx.new_page()
    said = []
    lost.on("console", lambda m: said.append(m.text) if m.type == "error" else None)
    lost.goto(BASE + miss_path)
    lost.wait_for_timeout(300)
    bad = [x for x in said if "Content Security Policy" in x or "invalid source" in x]
    check("and opening it says nothing about the policy in the console", not bad, "; ".join(bad[:2]))
    lost.close()

    print("\nSTATIC — assets are covered too")
    st = ctx.request.get(BASE + "/static/skribl/gifenc.min.js")
    check("static assets carry the security headers",
          any(k.lower() == "content-security-policy" for k in st.headers)
          and st.headers.get("x-content-type-options") == "nosniff")

    print("\nWHAT NO PAGE EVER USES — the camera, the microphone, where you are (Dec 24)")
    # Nothing here asks for any of them, and one header makes that a rule the
    # browser keeps (skribl/security.py NEVER_USED): on Skribl's own pages (the
    # blueprint's hook) and on every other answer of the app's (the site's
    # pages, a file, a page nothing answers: the app's own hook).
    NEVER = "camera=(), microphone=(), geolocation=()"
    said = {}
    for name, path in (("the Pad", "/skribl-pad"), ("Flip", "/flip"), ("the site's Home", "/"), ("a file", "/static/skribl/gifenc.min.js"),
                       ("the health check", "/healthz"), ("a page nothing answers", miss_path)):
        said[name] = ctx.request.get(BASE + path).headers.get("permissions-policy")
    check("every answer says its page uses no camera, no microphone and not where you are (Permissions-Policy): the Pad,"
          " Flip, the site's Home, a file, the health check and a page nothing answers",
          all(v == NEVER for v in said.values()), json.dumps(said))
    ask = ctx.new_page()
    heard = []
    ask.on("console", lambda m: heard.append(m.text) if m.type in ("error", "warning") else None)
    may = {}
    for name, path in (("the Pad", "/skribl-pad"), ("the site's Home", "/")):
        ask.goto(BASE + path)
        ask.wait_for_timeout(300)
        may[name] = ask.evaluate("""() => { const f = document.featurePolicy || document.permissionsPolicy; if (!f) return null;
          const o = {}; ['camera', 'microphone', 'geolocation', 'publickey-credentials-get', 'fullscreen'].forEach(k => { o[k] = f.allowsFeature(k); }); return o; }""")
    ask.close()
    bad = [x for x in heard if "ermissions" in x or "eature" in x]
    check("...and the browser reads it so: on the Pad and on Home none of the three may be asked for, a passkey and full"
          " screen still may, and the header draws no word in the console",
          all(m == {"camera": False, "microphone": False, "geolocation": False, "publickey-credentials-get": True, "fullscreen": True}
              for m in may.values()) and not bad, json.dumps(may) + ("; said: " + "; ".join(bad[:2]) if bad else ""))

    br.close()

ok = sum(1 for o, _ in results if o)
print("\n" + "=" * 60)
print(f"{ok}/{len(results)} passed")
for o, n in results:
    if not o:
        print(f"  FAILED: {n}")
raise SystemExit(0 if ok == len(results) else 1)
