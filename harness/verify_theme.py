"""Light mode: the setting, the flash, and the one thing that must NOT follow it.

Skribl was drawn dark. The palette, the two brand marks, the accent purple and
every shadow in the sheet were chosen against a near-black ground, and v230/v232
moved 179 neutral literals into `:root` so a second ramp could exist at all.
This suite guards the four things that make that ramp a feature rather than a
liability.

1. IT FOLLOWS THE DEVICE UNTIL TOLD OTHERWISE (v292; outside review of v291,
   SK-AUD-014, reversing v232). With nothing stored the chrome follows
   `prefers-color-scheme`; an explicit dark or light ignores it, in both
   directions. The resolution lives in the inline boot and lib/theme.js, NOT
   in a `@media (prefers-color-scheme: light)` rule — the light ramp is one
   block keyed on data-theme="light", and a media rule would be a second copy
   of it to drift. Both OS preferences are emulated for each of the four
   cases, because a rule that only misfires under one of them is exactly what
   nearly shipped in v232.

2. IT DOES NOT FLASH. The setting lives in localStorage, which no stylesheet can
   read. Every script in both templates is deferred but the two small ones the
   canvas's early layout needs (verify_surfaces.py pins that, and neither
   reads the theme), so if the attribute were stamped by lib/theme.js the browser would
   already have painted a dark frame — a black flash on every navigation, for
   the users who chose light specifically to avoid one. The inline boot script
   in <head> is what prevents it, and the test for it is to serve the page with
   EVERY external script blocked: if the theme is still right, nothing deferred
   was needed to get it.

3. A DRAWING DOES NOT FOLLOW IT. This is the load-bearing rule and the reason
   the whole job was scoped to "chrome only". A drawing's ground is part of the
   drawing — it is what gets exported, posted, and seen by other people — so a
   UI preference must never repaint it. What the theme DOES pick is where a new
   drawing starts (owner, of the mock: "Do Paper."): Paper in light, the dark
   canvas in dark, and a canvas with nothing on it yet follows a switch,
   because nothing on it was chosen. A stroke, a ground picked by hand or a
   restored draft ends that. The checks are pixel ones, read off a screenshot:
   the Pad's ground is a CSS background under a transparent bitmap, so its
   bitmap cannot say what the theme did to it, and no amount of reading CSS
   would tell you that as plainly as the screen does.

4. THE RAMP CANNOT ROT. The failure mode for a two-theme palette is silent: add
   a token to `:root` next month, forget the light value, and that one control
   keeps its dark colour in light mode while everything around it flips. Rather
   than a hand-kept list of tokens, the assertion is structural — every NEUTRAL
   colour token must be overridden — which lets the accent family and the radii
   and easings through automatically because they are not neutral colours.

The luminance sweep at the end is the coarse net: it walks the chrome of both
surfaces in light mode and fails on any element still painting a dark ground.
That is how the nine translucent `rgba()` surfaces were caught, which the first
pass missed entirely because Phase 1 had only converted `rgba(255,255,255,a)`.
"""
import base64
import json
import pathlib
import re
import sys
from assertions import make_check
import browsing
import os

BASE = os.environ.get("SKRIBL_BASE", "http://127.0.0.1:5001")
ROOT = pathlib.Path(__file__).resolve().parent.parent
CSS = ROOT / "skribl" / "static" / "styles.css"
TPL = ROOT / "skribl" / "templates" / "skribl"

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    print("SKIP: playwright is not installed")
    sys.exit(0)

results = []


check = make_check(results)


# ---------------------------------------------------------------- static ----
css = CSS.read_text(encoding="utf-8")


# Every script file, matched by PATH. Script URLs carry a cache-buster
# (lib/theme.js?v=3675407e), so the glob "**/*.js" matched none of them and
# "every script blocked" blocked nothing: the no-flash checks passed with the
# inline boot's theme stamp deleted.
SCRIPT_FILE = re.compile(r"\.js(\?|$)")


def token_block(pattern):
    m = re.search(pattern + r"\s*\{(.*?)\n\}", css, re.S | re.M)
    if not m:
        return {}
    return dict(re.findall(r"(--[a-z0-9-]+)\s*:\s*([^;]+);", m.group(1)))


def as_rgb(value):
    """Hex or a bare `r,g,b` triplet — the two forms tokens are written in.

    The triplets exist because nine chrome surfaces are translucent: you cannot
    fade a hex to a percentage inside `rgba()`, so those tokens carry channels
    and the call site supplies the alpha. They are colours and must flip.
    """
    v = value.strip()
    m = re.fullmatch(r"#([0-9a-fA-F]{3}|[0-9a-fA-F]{6})", v)
    if m:
        h = m.group(1)
        if len(h) == 3:
            h = "".join(c * 2 for c in h)
        return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
    m = re.fullmatch(r"(\d{1,3})\s*,\s*(\d{1,3})\s*,\s*(\d{1,3})", v)
    if m:
        return tuple(int(x) for x in m.groups())
    return None


print("THEME — the stylesheet has a second ramp, and it is complete")
dark_tokens = token_block(r"^:root")
light_tokens = token_block(r'^:root\[data-theme="light"\]')
check("styles.css defines a light ramp",
      len(light_tokens) > 30,
      f"{len(light_tokens)} tokens overridden under [data-theme=light]")

# Structural rather than curated: a neutral is a colour whose channels are
# within 30 of each other, which is precisely the set that has to flip. The
# accent family (#7c5cff, #5b8cff, #9179ff and the four ui-* aliases of them)
# is chromatic and stays put by design; radii and easings are not colours.
# One exemption, and it is a rule rather than a list: a token named for the
# CANVAS is not chrome. The empty-state hint is painted on the drawing surface,
# whose colour is the drawing's rather than the theme's, so its ink follows the
# ground (.light-bg) and never the theme — and having it in :root as a named
# token is what makes that a visible decision rather than a literal somebody
# missed.
unflipped = []
for name, value in dark_tokens.items():
    if "canvas" in name:
        continue
    rgb = as_rgb(value)
    if rgb and max(rgb) - min(rgb) <= 30 and name not in light_tokens:
        unflipped.append(name)
check("every neutral token in :root is overridden for light",
      not unflipped,
      ", ".join(unflipped[:6]) or "the accent and the non-colour tokens are the "
      "only things left alone, which is what should be left alone")

# The phrase appears twice in the sheet's PROSE, in the paragraph recording why
# there is no such rule. Strip comments before looking for the rule itself.
# The neutral ratchet in verify_surfaces.py covers the greys. It cannot cover
# the CHROMATIC inks, because a red is not a neutral by any measure — and those
# are exactly what phase 1 walked past. The danger red, the warn amber and the
# ok green were every one of them picked against a near-black ground; #f4326f
# measures 3.32:1 on the light menu sheet, and it is what "Clear all" is
# written in. So the rule for ink is stricter than the rule for greys: no
# literal at all. #fff is excluded (it is text on a coloured fill, and stays
# white in both themes) and so is #0d0f14 (the dark canvas, which is the
# document's colour, not the chrome's).
INK = re.compile(r"(?<![-\w])(?:color|fill|stroke)\s*:\s*([^;{}]+)")
stray_ink = {}
for sheet in ("styles.css", "flip.css"):
    body = (CSS.parent / sheet).read_text(encoding="utf-8")
    body = re.sub(r"/\*.*?\*/", "", body, flags=re.S)
    body = re.sub(r"^:root(?:\[[^\]]*\])?\s*\{.*?\n\}", "", body, flags=re.S | re.M)
    found = sorted({h.lower() for m in INK.finditer(body)
                    for h in re.findall(r"#[0-9a-fA-F]{3,6}\b", m.group(1))}
                   - {"#fff", "#ffffff", "#0d0f14"})
    if found:
        stray_ink[sheet] = found
check("every ink in the chrome is a token, not a literal",
      not stray_ink,
      "; ".join(f"{k}: {', '.join(v)}" for k, v in stray_ink.items())
      or "a chromatic literal is a colour that cannot follow the theme, and it "
         "will not show up in a grey audit")

check("no prefers-color-scheme rule in the stylesheet: the ramp is one block, resolved by the boot",
      "prefers-color-scheme" not in re.sub(r"/\*.*?\*/", "", css, flags=re.S),
      "a media rule would be a second copy of the light ramp to drift — the OS "
      "is followed by stamping data-theme, in _skribl_theme_boot.html and lib/theme.js")

# A TOKEN NOTHING READS IS A COLOUR THAT CANNOT BE WRONG, AND SHIPS ANYWAY.
# --line-mid-2 sat in both ramps and was read by no stylesheet, script,
# template or line of python (the colour audit of Nov 21, fix D); it rode in
# the link player's stylesheet too, which carries the light block whole and is
# on a byte budget. Read here: every name this sheet declares, against var()
# in every hand-written sheet of Skribl's and of the site's, and the bare name
# in any script, template or python (a script may read or set one by name).
# THE THREE DERIVED SHEETS ARE NOT READERS: player.css, fullband.css and
# gallerysection.css copy what the sources give them (harness/tools/
# cssgraph.py), so a name that lives only there is read by nothing.
_DERIVED = {"player.css", "fullband.css", "gallerysection.css"}
_bare = re.sub(r"/\*.*?\*/", " ", css, flags=re.S)
_declared = sorted(set(re.findall(r"(--[\w-]+)\s*:", _bare)))
_sheets = [p for d in (ROOT / "skribl" / "static", ROOT / "social" / "static")
           for p in sorted(d.glob("*.css")) if p.name not in _DERIVED]
_css_text = "\n".join(re.sub(r"/\*.*?\*/", " ", p.read_text(encoding="utf-8"), flags=re.S) for p in _sheets)
_other_text = "\n".join(p.read_text(encoding="utf-8", errors="replace")
                        for d, pats in ((ROOT / "skribl", ("static/*.js", "static/lib/*.js", "templates/skribl/*.html", "*.py")),
                                        (ROOT / "social", ("static/*.js", "templates/social/*.html", "*.py")))
                        for pat in pats for p in sorted(d.glob(pat)))
_unread = [t for t in _declared
           if not re.search(r"var\(\s*" + re.escape(t) + r"\s*[,)]", _css_text)
           and not re.search(re.escape(t) + r"(?![\w-])", _other_text)]
check("the stylesheet declares tokens, and every one is read by something (a var() in a hand-written"
      " sheet, or its name in a script, a template or python): none rides along unread",
      len(_declared) > 100 and not _unread,
      ", ".join(_unread[:8]) or f"{len(_declared)} names, {len(_sheets)} sheets read")

# ONE COLOUR, ONE NAME TO SET IT BY (the colour audit of Nov 21, choice 10;
# the owner's "All yes"). Five names were the one second ink, each written
# out in both ramps (--text-secondary, --text-muted, --text-soft, -2, -3), and
# five the accent's violet (--accent, --ui-hi, --ui-active, --ui-line,
# --focus-ring); nothing but care kept each five the same. Four of each point
# at the one now, so a change to the ink or the violet is one edit and can
# drift nowhere. No colour moved (docs/COLOR-TOKENS.md made again: only the
# rows the choices meant to move moved). Read on the ramps themselves: the
# dark one (the sheet's first :root) and the light one (:root[data-theme=
# "light"]); a scope that sets its own (the light sheets' glass, "more
# contrast") is free to, as before.
_ALIAS = {"--text-secondary": ("--text-muted", "--text-soft", "--text-soft-2", "--text-soft-3"),
          "--accent": ("--ui-hi", "--ui-active", "--ui-line", "--focus-ring")}
_ramps = {"dark": re.search(r"^:root\s*\{(.*?)\n\}", _bare, re.S | re.M),
          "light": re.search(r'^:root\[data-theme="light"\]\s*\{(.*?)\n\}', _bare, re.S | re.M)}
_off_alias = []
for _rn, _rm in _ramps.items():
    _decls = dict(re.findall(r"(--[\w-]+)\s*:\s*([^;]+);", _rm.group(1))) if _rm else {}
    for _one, _names in _ALIAS.items():
        for _nm in _names:
            _v = " ".join(_decls.get(_nm, "").split())
            # the dark ramp must say it; the light one says it where it says the name at all
            if (_rn == "dark" or _nm in _decls) and _v != f"var({_one})":
                _off_alias.append(f"{_rn} {_nm}: {_v or 'not declared'}")
check("one colour, one name to set it by: in both ramps the second ink's four other names point at --text-secondary and"
      " the violet's four roles at --accent, none of them written out again",
      all(_ramps.values()) and not _off_alias, "; ".join(_off_alias[:8]) or "all eight are the one's, in both ramps")

# NO SHEET THINS ITS LETTERS (the colour audit of Nov 21, choice 8; the owner's
# "All yes"). Six lines asked the browser to draw every letter with grey
# smoothing alone: the editors' body and the amber pill, the site's body, and
# the sheets Skribl's Gallery, Library and feed carry in their own pages. That
# property does nothing on an iPhone or on Windows; on a Mac it draws letters
# thinner than the system would, and thin light words on a dark ground are
# where it hurts. Gone, and held gone here: the property's name as a
# DECLARATION (comments taken out first, so a sentence about it is not it) in
# any stylesheet, derived ones too, and in any template's own style.
_SMOOTH = re.compile(r"(?:^|[;{\s])-(?:webkit|moz)-(?:osx-)?font-smoothing\s*:", re.M)
_thin = []
for _d, _pat in ((ROOT / "skribl" / "static", "*.css"), (ROOT / "social" / "static", "*.css"),
                 (ROOT / "skribl" / "templates" / "skribl", "*.html"), (ROOT / "social" / "templates" / "social", "*.html")):
    for _p in sorted(_d.glob(_pat)):
        _t = _p.read_text(encoding="utf-8", errors="replace")
        _t = re.sub(r"/\*.*?\*/", " ", _t, flags=re.S)
        if _p.suffix == ".html":
            _t = re.sub(r"\{#.*?#\}", " ", _t, flags=re.S)
        _n = len(_SMOOTH.findall(_t))
        if _n:
            _thin.append(f"{_p.parent.name}/{_p.name} ({_n})")
check("no stylesheet and no page's own style asks for its letters to be thinned (the smoothing property, as a "
      "declaration, in Skribl's sheets and the site's, the derived ones, and every template)",
      not _thin, "; ".join(_thin) or "none in any sheet or template")

print("\nTHEME — both surfaces carry the same switch, wired to the same key")
MENU = (TPL / "_skribl_menu.html").read_text(encoding="utf-8")   # the ⋯ menu both editors include (after v323)
for name in ("skribl_editor.html", "skribl_flip.html"):
    html = (TPL / name).read_text(encoding="utf-8")
    if "_skribl_menu.html" in html:
        html += MENU
    check(f"{name}: has a Theme row with System, Dark and Light",
          'id="themeSeg"' in html and ">Theme<" in html
          and 'data-theme="system"' in html and 'data-theme="dark"' in html and 'data-theme="light"' in html)
    check(f"{name}: stamps the theme before paint, inline and undeferred",
          "_skribl_theme_boot.html" in html,
          "a deferred script cannot beat the first paint")

boot = (TPL / "_skribl_theme_boot.html").read_text(encoding="utf-8")
lib = (ROOT / "skribl" / "static" / "lib" / "theme.js").read_text(encoding="utf-8")
check("the boot script and the library read the SAME key",
      "skribl_theme_v1" in boot and "skribl_theme_v1" in lib,
      "two copies of a contract are two things to drift")
check("the boot script cannot throw the page down",
      "try{" in boot.replace(" ", "") and "catch" in boot,
      "localStorage throws on ACCESS in Safari private mode, not just on write")


# ------------------------------------------------------------------ live ----
KEY = "skribl_theme_v1"
SURFACES = [("Pad", "/skribl-pad"), ("Flip", "/flip")]


def lum(rgb):
    return 0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2]


def opaque(colour):
    m = re.findall(r"[\d.]+", colour or "")
    return len(m) >= 3 and (len(m) < 4 or float(m[3]) > 0.05)


def parse(colour):
    m = re.findall(r"[\d.]+", colour or "")
    if len(m) < 3:
        return None
    return tuple(float(x) for x in m[:3])


def rel(c):
    """WCAG relative luminance, for the contrast ratios below."""
    out = []
    for v in c:
        v = v / 255.0
        out.append(v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4)
    return 0.2126 * out[0] + 0.7152 * out[1] + 0.0722 * out[2]


def ratio(a, b):
    la, lb = rel(a), rel(b)
    if la < lb:
        la, lb = lb, la
    return (la + 0.05) / (lb + 0.05)


# The grounds a drawing can start on (lib/canvasground.js), and the one other
# swatch the checks pick by hand.
PAPER, DARK_GROUND, WHITE = "#f6f2ea", "#0d0f14", "#ffffff"
GROUND_NAME = {PAPER: "Paper", DARK_GROUND: "the dark canvas", WHITE: "White"}
# Where each editor's ground is painted (a CSS background, under the drawing's
# transparent bitmap), and where it is drawn on.
GROUND_EL = {"Pad": ".canvas-wrap", "Flip": "#pad"}
INK_EL = {"Pad": "#canvas", "Flip": "#pad"}

_PIXEL = """async (b64) => {
  const img = new Image(); img.src = 'data:image/png;base64,' + b64; await img.decode();
  const c = document.createElement('canvas'); c.width = img.width; c.height = img.height;
  const x = c.getContext('2d'); x.drawImage(img, 0, 0);
  const d = x.getImageData(img.width >> 1, img.height >> 1, 1, 1).data;
  return [d[0], d[1], d[2]];
}"""


def painted(pg, label, fy=0.22):
    """The colour on SCREEN at the middle of the canvas, fy of the way down —
    above the line the checks draw through the middle, and clear of the
    edges. A screenshot, because what covers the ground is the
    screen's business: its rect or its style would say what it should be."""
    b = pg.locator(GROUND_EL[label]).bounding_box()
    x, y = b["x"] + b["width"] / 2, b["y"] + b["height"] * fy
    png = pg.screenshot(clip={"x": x - 2, "y": y - 2, "width": 4, "height": 4})
    return tuple(pg.evaluate(_PIXEL, base64.b64encode(png).decode()))


def near(rgb, hexc, tol=3):
    want = tuple(int(hexc[i:i + 2], 16) for i in (1, 3, 5))
    return rgb is not None and all(abs(a - b) <= tol for a, b in zip(rgb, want))


def draw_line(pg, label):
    """One real stroke across the middle of the editor's canvas."""
    b = pg.locator(INK_EL[label]).bounding_box()
    cx, cy = b["x"] + b["width"] / 2, b["y"] + b["height"] / 2
    pg.mouse.move(cx - 80, cy)
    pg.mouse.down()
    for i in range(1, 9):
        pg.mouse.move(cx - 80 + i * 20, cy + (i % 2) * 4)
    pg.mouse.up()
    pg.wait_for_timeout(300)


# The ground as the app holds it, the swatch it lights, what it would save and
# post, and (Flip) the page's thumbnail in the strip, which paints its ground
# into its own bitmap.
_GROUND_STATE = """() => {
  const f = typeof serializeFlip === 'function' ? serializeFlip({}).frames[0]
                                                : serializeSkribl().frames[0];
  const b = f && f.background;
  const tile = typeof _tiles === 'function' && _tiles()[0] ? _tiles()[0].querySelector('canvas') : null;
  let thumb = null;
  if (tile && tile.width) {
    const d = tile.getContext('2d').getImageData(2, 2, 1, 1).data;
    thumb = [d[0], d[1], d[2]];
  }
  return {
    bg: String(bgColor).toLowerCase(),
    lit: [...document.querySelectorAll('.bg-swatch.active')].map(e => (e.dataset.bg || 'custom').toLowerCase()),
    saved: String((b && b.color) || b).toLowerCase(),
    thumb: thumb
  };
}"""


def ground(pg, label):
    st = pg.evaluate(_GROUND_STATE)
    st["px"] = painted(pg, label)
    return st


def on(st, hexc):
    """Painted, held, lit and saved: the whole of what a ground is."""
    return (near(st["px"], hexc) and st["bg"] == hexc and st["lit"] == [hexc]
            and st["saved"] == hexc)


def theme(pg, mode):
    pg.evaluate("(m) => window.SkriblTheme.set(m)", mode)
    pg.wait_for_timeout(350)


with sync_playwright() as p:
    browser = p.chromium.launch()

    for label, path in SURFACES:
        print(f"\nTHEME [{label}] — nothing stored follows the OS; a choice ignores it")
        for scheme in ("light", "dark"):
            for stored, want in ((None, scheme), ("system", scheme), ("dark", "dark"), ("light", "light")):
                page = browser.new_page(viewport={"width": 1000, "height": 900},
                                        color_scheme=scheme)
                page.goto(BASE + path, wait_until="load")
                page.wait_for_timeout(400)
                page.evaluate("() => { for (const k of Object.keys(localStorage))"
                              " if (k.indexOf('skribl') === 0) localStorage.removeItem(k); }")
                if stored:
                    page.evaluate(f"(v) => localStorage.setItem('{KEY}', v)", stored)
                page.reload(wait_until="load")
                page.wait_for_timeout(700)
                attr = page.evaluate("() => document.documentElement.getAttribute('data-theme')")
                bg = parse(page.evaluate(
                    "() => getComputedStyle(document.body).backgroundColor"))
                # DARK IS SAID OUT LOUD (after v330, Settings at /social): the
                # attribute is "dark", never left off, so a host page can tell a
                # choice from nothing stamped (follow the device).
                _ok = (attr == "light" and bg is not None and lum(bg) > 150) if want == "light" \
                      else (attr == "dark" and bg is not None and lum(bg) < 60)
                check(f"{label}: OS {scheme}, stored {stored or 'nothing'} -> {want}",
                      _ok, f"data-theme={attr!r} body luminance {lum(bg):.0f}")
                _mode = page.evaluate("() => window.SkriblTheme.mode()")
                check(f"{label}: ...and the switch shows the CHOICE, {stored or 'system'}",
                      _mode == (stored or "system") and page.evaluate(
                          f"() => document.querySelector('#themeSeg button.on').dataset.theme") == (stored or "system"),
                      f"mode={_mode!r}")
                page.close()
        # THE OS CHANGES ITS MIND while a system-following page is open.
        page = browser.new_page(viewport={"width": 1000, "height": 900}, color_scheme="dark")
        page.goto(BASE + path, wait_until="load")
        page.wait_for_timeout(400)
        page.evaluate(f"() => localStorage.removeItem('{KEY}')")
        page.reload(wait_until="load")
        page.wait_for_timeout(600)
        page.emulate_media(color_scheme="light")
        page.wait_for_timeout(300)
        check(f"{label}: a system-following page follows the OS when it changes",
              page.evaluate("() => document.documentElement.getAttribute('data-theme')") == "light",
              "the attribute did not follow the media query's change event")
        page.evaluate("() => window.SkriblTheme.set('dark')")
        page.emulate_media(color_scheme="light")
        page.wait_for_timeout(300)
        check(f"{label}: ...and an explicit dark does not",
              page.evaluate("() => document.documentElement.getAttribute('data-theme')") == "dark")
        page.close()

        print(f"THEME [{label}] — the switch sets it, and it survives a reload")
        page = browser.new_page(viewport={"width": 1000, "height": 900})
        page.goto(BASE + path, wait_until="load")
        page.wait_for_timeout(700)
        page.evaluate("() => { for (const k of Object.keys(localStorage))"
                      " if (k.indexOf('skribl_theme') === 0) localStorage.removeItem(k); }")
        page.evaluate("() => window.SkriblTheme.set('light')")
        page.wait_for_timeout(200)
        check(f"{label}: choosing light stamps the attribute",
              page.evaluate("() => document.documentElement.getAttribute('data-theme')") == "light")
        check(f"{label}: ...and stores it",
              page.evaluate(f"() => localStorage.getItem('{KEY}')") == "light")
        page.reload(wait_until="load")
        page.wait_for_timeout(700)
        check(f"{label}: it is still light after a reload",
              page.evaluate("() => document.documentElement.getAttribute('data-theme')") == "light",
              "a preference that does not survive navigation is not a preference")

        # THE FLASH TEST. Serve the page with every external script blocked: no
        # app.js, no flip.js, no lib/theme.js. If the attribute is still there,
        # the inline head script did it, and the browser therefore never had a
        # frame in which to paint the wrong ground.
        naked = browser.new_page(viewport={"width": 1000, "height": 900},
                                 storage_state=page.context.storage_state())
        naked.route(SCRIPT_FILE, lambda route: route.abort())
        naked.goto(BASE + path, wait_until="domcontentloaded")
        check(f"{label}: light is applied with EVERY script file blocked",
              naked.evaluate("() => document.documentElement.getAttribute('data-theme')") == "light",
              "if this needs a deferred script, users who chose light get a "
              "black flash on every single navigation")
        naked.close()
        # ...AND DARK IS SAID OUT LOUD by the boot alone (after v330, Settings
        # at /social): dark chosen on a LIGHT device, every script file blocked.
        # A host page tells "dark" from "nothing stamped" (follow the device),
        # so the boot must say it before anything paints, not leave it off.
        naked = browser.new_page(viewport={"width": 1000, "height": 900}, color_scheme="light")
        naked.add_init_script(f"try {{ localStorage.setItem('{KEY}', 'dark'); }} catch (e) {{}}")
        naked.route(SCRIPT_FILE, lambda route: route.abort())
        naked.goto(BASE + path, wait_until="domcontentloaded")
        _said = naked.evaluate("() => [document.documentElement.getAttribute('data-theme'),"
                               " getComputedStyle(document.body).backgroundColor]")
        check(f"{label}: dark chosen on a light device is said out loud, data-theme=\"dark\", with EVERY script file blocked",
              _said[0] == "dark" and parse(_said[1]) is not None and lum(parse(_said[1])) < 60,
              f"data-theme={_said[0]!r}, body {_said[1]}: dark used to be the attribute left off")
        naked.close()

        # THE WORDMARK IS NOT A TILE. `.brand svg` carries a 34px rounded tile
        # with a drop shadow, meant for the PLAYER's logo — and it was catching
        # Pad's wordmark too. On the near-black header a black shadow over a
        # black ground is invisible, so the mistake survived; light mode drew it
        # as a pale rounded rectangle around the mark's bounding box and SKRIBL
        # PAD looked like a sticker stuck onto the header. Reported from a
        # phone, which is where the two surfaces sit side by side. The pin is
        # PARITY rather than a literal: whatever the marks wear, they wear the
        # same thing, which is the property that was actually broken. (Read where
        # the editors draw for something else: on their own pages the pill stands
        # in the mark's place since Dec 28.)
        naked = browser.new_page(viewport={"width": 1000, "height": 900}, storage_state=page.context.storage_state())
        naked.goto(BASE + path + "?compose=1", wait_until="load")
        naked.wait_for_timeout(500)
        mark = naked.evaluate("""() => {
          const m = document.querySelector('.brand .brand-mark')
                 || document.querySelector('.flip-word .brand-mark');
          if (!m) return null;
          const cs = getComputedStyle(m);
          return { shadow: cs.boxShadow, radius: cs.borderRadius };
        }""")
        naked.close()
        check(f"{label}: the wordmark wears no tile — no plate, no drop shadow",
              mark is not None
              and mark["shadow"] in ("none", "")
              and mark["radius"] in ("0px", "", "0px 0px 0px 0px"),
              f"{mark} — a shadow that is invisible on a dark ground is a "
              f"sticker on a light one, and Flip never had one")

        print(f"THEME [{label}] — the chrome flips and a drawing does not")
        # Something on the canvas first: a BLANK canvas follows the theme on
        # purpose (lib/canvasground.js), and what must never move is a drawing.
        draw_line(page, label)
        shots = {}
        for mode in ("dark", "light"):
            page.evaluate("(m) => window.SkriblTheme.set(m)", mode)
            page.wait_for_timeout(400)
            shots[mode] = page.evaluate("""() => {
              const out = {};
              const el = document.querySelector('.header');
              out.header = el ? getComputedStyle(el).backgroundColor : null;
              const t = document.querySelector('.toolbar, .flip-tools');
              out.toolbar = t ? getComputedStyle(t).backgroundColor : null;
              out.body = getComputedStyle(document.body).backgroundColor;
              const c = document.querySelector('canvas');
              out.canvasBg = c ? getComputedStyle(c).backgroundColor : null;
              return out;
            }""")
            # The ground as it is PAINTED. This used to read the middle of the
            # first canvas's bitmap. Flip paints its ground into its bitmap, so
            # there that saw it; the Pad's bitmap is transparent over a CSS
            # ground, so on the Pad it read the same whatever the theme did.
            shots[mode]["px"] = painted(page, label)
        for part in ("header", "toolbar", "body"):
            d, l = parse(shots["dark"][part]), parse(shots["light"][part])
            if d is None or l is None:
                continue
            # Some rows paint nothing of their own — the toolbar is transparent
            # and what you see through it is the body. Comparing rgba(0,0,0,0)
            # to itself says nothing about the theme; the body assertion two
            # lines down is what actually covers that ground.
            if not opaque(shots["dark"][part]) and not opaque(shots["light"][part]):
                continue
            check(f"{label}: the {part} is dark in dark and light in light",
                  lum(d) < 70 < lum(l),
                  f"{lum(d):.0f} -> {lum(l):.0f}")
        check(f"{label}: a drawing's ground is IDENTICAL in both themes",
              shots["dark"]["px"] is not None
              and shots["dark"]["px"] == shots["light"]["px"],
              f"{shots['dark']['px']} vs {shots['light']['px']} — a drawing's "
              f"ground is part of the drawing, and a UI preference must not "
              f"repaint what other people are going to see")

        print(f"THEME [{label}] — nothing in the chrome is left dark")
        page.evaluate("() => window.SkriblTheme.set('light')")
        page.wait_for_timeout(400)
        dark_spots = page.evaluate("""() => {
          const out = [];
          const nodes = document.querySelectorAll(
            '.header, .toolbar, .flip-tools, .pagebar, .menu-sheet, .flip-menu,'
            + ' .drawer, .panel, .filmstrip, .autosave-status, .seg, .btn,'
            + ' .icon-btn, .tool-btn, .tool-open, .menu-item');
          for (const el of nodes) {
            const r = el.getBoundingClientRect();
            if (!r.width || !r.height) continue;
            const bg = getComputedStyle(el).backgroundColor;
            const m = (bg || '').match(/[\\d.]+/g);
            if (!m || m.length < 3) continue;
            const a = m.length > 3 ? parseFloat(m[3]) : 1;
            if (a < 0.35) continue;              // a faint wash reads as its parent
            const L = 0.2126*+m[0] + 0.7152*+m[1] + 0.0722*+m[2];
            // The accent purple is a deliberate dark fill in BOTH themes — it
            // is the brand, it carries white text, and it does not flip.
            const chroma = Math.max(+m[0],+m[1],+m[2]) - Math.min(+m[0],+m[1],+m[2]);
            if (L < 90 && chroma < 40) {
              out.push((el.id || el.className.toString().slice(0, 30)) + ' ' + bg);
            }
          }
          return out;
        }""")
        check(f"{label}: no chrome surface is still painting a dark ground",
              not dark_spots,
              "; ".join(dark_spots[:4]) or "every opaque neutral surface flipped")

        # Legibility. THE THRESHOLD IS NOT AN ABSOLUTE ONE, and the first
        # version of this got that wrong: it demanded 4.5:1 of every label and
        # failed on `.menu-version` at 4.42, which is the version footer — a
        # deliberately tertiary line that is dim in BOTH themes. Passing it
        # would have meant darkening the whole upper half of the light text
        # ramp, i.e. breaking the mirrored relationship on purpose to satisfy a
        # number about something this work did not touch.
        #
        # What light mode is actually answerable for is not regressing. So each
        # element is measured in both themes and light must be at least as
        # legible as dark, with a 3:1 floor underneath — the WCAG level for
        # large text and UI components, below which something is not dim, it is
        # unreadable. An ink tuned for a dark ground that washes out on a light
        # one shows up here as a DROP, which is exactly the defect (#f4326f at
        # 3.32:1 on the menu sheet) that the semantic tokens exist for.
        #
        # THE MENU HAS TO BE OPEN. Its rows are where the smallest, softest
        # text lives, and a hidden element has no rect — the first version swept
        # a closed menu, found nothing on a neutral ground on Flip, and passed
        # at a triumphant 99:1 having measured nothing at all.
        page.click("#menuBtn" if label == "Pad" else "#moreBtn")
        page.wait_for_timeout(400)
        SWEEP = """() => {
          const rel = c => {
            const f = v => { v/=255; return v <= 0.03928 ? v/12.92
                                     : Math.pow((v+0.055)/1.055, 2.4); };
            return 0.2126*f(c[0]) + 0.7152*f(c[1]) + 0.0722*f(c[2]);
          };
          const num = s => { const m=(s||'').match(/[\\d.]+/g);
                             return m && m.length>=3 ? m.slice(0,3).map(Number) : null; };
          const ground = el => {
            for (let n = el; n; n = n.parentElement) {
              const raw = getComputedStyle(n).backgroundColor;
              const m = num(raw), a = (raw.match(/[\\d.]+/g) || []);
              if (m && (a.length < 4 || parseFloat(a[3]) > 0.85)) return m;
            }
            return null;
          };
          const out = {};
          const sel = '.menu-row-label, .menu-item span,'
                    + ' .menu-item .menu-item-text, .menu-item.danger span,'
                    + ' .header .btn-label,'
                    + ' .menu-version, .menu-row-note, .autosave-status';
          let i = 0;
          for (const el of document.querySelectorAll(sel)) {
            const r = el.getBoundingClientRect();
            if (!r.width || !r.height) { i++; continue; }
            const fg = num(getComputedStyle(el).color);
            const bg = ground(el);
            if (!fg || !bg) { i++; continue; }
            const a = rel(fg), b = rel(bg);
            // Keyed by ordinal so the two themes line up element for element.
            out['#' + i] = {
              ratio: (Math.max(a,b)+0.05)/(Math.min(a,b)+0.05),
              what: (el.className.toString().slice(0,26) || el.tagName)
                    + ' ' + getComputedStyle(el).color
                    + ' on rgb(' + bg.join(',') + ')'
            };
            i++;
          }
          return out;
        }"""
        seen = {}
        for mode in ("dark", "light"):
            page.evaluate("(m) => window.SkriblTheme.set(m)", mode)
            page.wait_for_timeout(300)
            seen[mode] = page.evaluate(SWEEP)
        check(f"{label}: the menu rows are actually on screen to be measured",
              len(seen["light"]) >= 6,
              f"{len(seen['light'])} laid-out element(s) — a sweep over a "
              f"closed menu measures nothing and passes")

        # A drop is only a defect if it lands somewhere that matters. The ramp
        # is mirrored by RELATIONSHIP, not by arithmetic — that is the whole
        # design note above the light block — so small movements either way are
        # the point rather than a regression: a first attempt at this failed on
        # 6.72 -> 5.90 and 17.49 -> 17.04, neither of which anyone can see.
        #
        # So: a drop is allowed if what it lands on still clears AA outright,
        # and otherwise it may not lose more than 15%. #f4326f, the defect this
        # is for, went 5.5 -> 3.32 — under AA and down 40%, caught twice over.
        floor, drops = [], []
        for key, light_m in seen["light"].items():
            dark_m = seen["dark"].get(key)
            if light_m["ratio"] < 3.0:
                floor.append(f"{light_m['what']} {light_m['ratio']:.2f}:1")
            if (dark_m and light_m["ratio"] < 4.5
                    and light_m["ratio"] < dark_m["ratio"] * 0.85):
                drops.append(f"{light_m['what']} {dark_m['ratio']:.2f} -> "
                             f"{light_m['ratio']:.2f}")
        check(f"{label}: nothing in light mode falls below 3:1",
              not floor, "; ".join(floor[:4]))
        check(f"{label}: no text is MEANINGFULLY less legible in light than dark",
              not drops,
              "; ".join(drops[:4]) or "an ink tuned for a dark ground washing "
              "out on a light one shows up here as a drop under AA")
        # Printed, not asserted. The two dimmest things on the surface are the
        # version footer (tertiary by design, dim in both themes) and white on
        # the accent (identical in both themes, and older than this work) —
        # neither is a light-mode question, and both are worth a number.
        neutral = [(m["ratio"], m["what"]) for m in seen["light"].values()
                   if "on rgb(124,92,255)" not in m["what"]]
        if neutral:
            r, what = min(neutral)
            print(f"    dimmest light-mode text on a neutral ground: {r:.2f}:1 ({what})")
        page.close()

    print("\nTHEME — a new drawing starts on the theme's ground, and a drawing keeps its own")
    # The owner, of the mock (both editors, phone and desk): "Do Paper." The
    # theme picks only where a NEW drawing starts (rule 3); every check below is
    # on both editors, because each wires lib/canvasground.js on its own.
    _VP = {"width": 1000, "height": 900}
    _STORED = """() => { const r = localStorage.getItem(AUTOSAVE_KEY); if (!r) return false;
        const d = JSON.parse(r);
        return !!((d.strokes && d.strokes.length)
                  || (d.frames && d.frames.some(f => f.strokes && f.strokes.length))); }"""
    for label, path in SURFACES:
        # A NEW DRAWING, nothing stored, in each theme the OS can ask for.
        for scheme, want in (("light", PAPER), ("dark", DARK_GROUND)):
            pg = browser.new_page(viewport=_VP, color_scheme=scheme)
            browsing.goto(pg, BASE, path, settle=400)
            st = ground(pg, label)
            check(f"{label}: a new drawing in the {scheme} theme starts on {GROUND_NAME[want]}: painted, lit, saved",
                  on(st, want), str(st))
            if label == "Flip":
                check(f"Flip: ...and its page in the strip is on {GROUND_NAME[want]} too",
                      near(st["thumb"], want), f"thumbnail {st['thumb']}")
            if scheme == "light":
                # STILL BLANK, so it follows a switch, there and back.
                theme(pg, "dark")
                st = ground(pg, label)
                check(f"{label}: a blank canvas follows the theme to the dark canvas",
                      on(st, DARK_GROUND), str(st))
                theme(pg, "light")
                st = ground(pg, label)
                check(f"{label}: ...and back to Paper", on(st, PAPER), str(st))
                # A STROKE ends that: it is a drawing now, and stays on Paper.
                draw_line(pg, label)
                theme(pg, "dark")
                st = ground(pg, label)
                check(f"{label}: once there is a stroke, the theme never moves the ground",
                      on(st, PAPER), str(st))
            pg.close()

        # A GROUND PICKED BY HAND stays, whatever it is. Two picks are the
        # cases that matter. Paper in the dark theme is the ground the light
        # theme starts on, so a follow that compared colours instead of
        # remembering what it gave would take it for its own after light and
        # back, and paint it dark. Paper in the light theme is the swatch
        # already lit, so only the pick itself says the person chose it.
        for scheme, there, pick in (("light", "dark", WHITE), ("dark", "light", PAPER),
                                    ("light", "dark", PAPER)):
            pg = browser.new_page(viewport=_VP, color_scheme=scheme)
            browsing.goto(pg, BASE, path, settle=400)
            pg.evaluate("(c) => document.querySelector(`.bg-swatch[data-bg=\"${c}\"]`).click()", pick)
            pg.wait_for_timeout(200)
            # Read at EACH switch, not only at the end: a canvas that wrongly
            # follows one way follows straight back the other, and the round
            # trip alone ends where it began.
            theme(pg, there)
            st_there = ground(pg, label)
            theme(pg, scheme)
            st = ground(pg, label)
            check(f"{label}: {GROUND_NAME[pick]} picked by hand in the {scheme} theme is kept through {there} and back",
                  on(st_there, pick) and on(st, pick), f"in {there}: {st_there}; back in {scheme}: {st}")
            pg.close()

        # A RESTORED DRAFT keeps its own: drawn on the dark canvas, reopened
        # with the light theme chosen.
        pg = browser.new_page(viewport=_VP, color_scheme="dark")
        browsing.goto(pg, BASE, path, settle=400)
        draw_line(pg, label)
        pg.wait_for_function(_STORED, timeout=10000)
        pg.evaluate("() => window.SkriblTheme.set('light')")
        browsing.goto(pg, BASE, path, settle=400)
        st = ground(pg, label)
        check(f"{label}: a draft drawn on the dark canvas reopens on it in the light theme",
              pg.evaluate("() => document.documentElement.getAttribute('data-theme')") == "light"
              and on(st, DARK_GROUND), str(st))
        pg.close()

        # NEW SKRIBL is a new drawing: it starts on the theme's ground, and
        # its Undo brings back the ground the drawing had.
        pg = browser.new_page(viewport=_VP, color_scheme="light")
        browsing.goto(pg, BASE, path, settle=400)
        pg.evaluate("(c) => document.querySelector(`.bg-swatch[data-bg=\"${c}\"]`).click()", DARK_GROUND)
        draw_line(pg, label)
        if label == "Pad":
            # The stroke started a take, and New Skribl waits while one records
            # (verify_ux CLEAR ALL): it is ended first, as Done ends it.
            pg.evaluate("() => { if (recording) document.getElementById('recordBtn').click(); }")
            pg.wait_for_function("() => !recording", timeout=5000)
            pg.wait_for_timeout(300)
            pg.evaluate("() => document.getElementById('menuBtn').click()")
            pg.wait_for_timeout(400)
            pg.evaluate("() => document.getElementById('clearMenuItem').click()")    # Start: one tap (after v323)
        else:
            pg.evaluate("() => document.getElementById('miClearAll').click()")       # Start: one tap (after v323)
        pg.wait_for_timeout(600)
        st_new = ground(pg, label)
        check(f"{label}: New Skribl in the light theme starts on Paper",
              on(st_new, PAPER), str(st_new))
        # Pressed in the page, and only if it is there: a missing Undo is the
        # red check below, not a timeout that takes the rest of the suite.
        pg.evaluate("(sel) => { const b = document.querySelector(sel); if (b && !b.disabled) b.click(); }",
                    ".toast-action" if label == "Pad" else "#clearUndo")
        pg.wait_for_timeout(700)
        st = ground(pg, label)
        # Only after New Skribl really moved it: a New Skribl that never ran
        # leaves the dark canvas where it was, and that is not an Undo.
        check(f"{label}: ...and its Undo brings back the dark canvas the drawing was on",
              on(st_new, PAPER) and on(st, DARK_GROUND), f"after New Skribl {st_new}, after Undo {st}")
        pg.close()

    # NO FLASH OF THE WRONG GROUND. The Pad's canvas is dark in the sheet, and
    # Paper reaches it from a deferred script; with every script blocked, the
    # light theme's own rule has to have put Paper there already. Flip's #pad
    # wears the light chrome's raised surface until its script runs, which is
    # light in this theme and so no flash.
    naked = browser.new_page(viewport=_VP, color_scheme="light")
    naked.route(SCRIPT_FILE, lambda route: route.abort())
    naked.goto(BASE + "/skribl-pad", wait_until="domcontentloaded")
    naked.wait_for_timeout(300)
    _px = painted(naked, "Pad")
    check("Pad: in the light theme the canvas is Paper before any script has run",
          near(_px, PAPER), f"painted {_px} with every script file blocked — a dark "
          f"frame first is a flash on every load of a new drawing")
    naked.close()

    print("\nTHEME — the paper, said (the owner's B, Dec 11): a new drawing's papers on its empty canvas")
    # The rule stays (a new drawing starts on the theme's ground, "Do Paper.")
    # and the empty canvas says it, under its words: Dark, Paper and White,
    # the one it is on ringed, and "Everyone sees it on this paper"
    # (_skribl_paper_pick.html; DECISIONS.md, "The paper, said"). A tap is the
    # draw drawer's own pick (lib/paperpick.js presses the drawer's swatch), so
    # the ground is read as every check above reads one: on() is painted,
    # held, lit and saved. Both editors, through the one file each way.
    _PVP = {"width": 1000, "height": 900}
    _PICK = """() => { const p = document.querySelector('[data-paper-pick]'); if (!p) return null;
        const hint = p.closest('.canvas-empty-hint');
        const opts = [...p.querySelectorAll('[data-paper]')].map(b => { const r = b.getBoundingClientRect();
          const x = r.left + r.width / 2, y = r.top + r.height / 2, hit = document.elementFromPoint(x, y);
          return { name: b.textContent.trim(), hex: b.dataset.paper, pressed: b.getAttribute('aria-pressed'),
                   w: r.width, h: r.height, x: x, y: y, reach: !!hit && b.contains(hit),
                   vis: getComputedStyle(b).visibility, ink: getComputedStyle(b.querySelector('.paper-name')).color }; });
        const say = p.querySelector('.paper-say');
        return { opts: opts, say: say.textContent.trim(), sayH: say.getBoundingClientRect().height,
                 sayInk: getComputedStyle(say).color, hidden: hint.classList.contains('hidden'),
                 group: p.getAttribute('role') + ':' + p.getAttribute('aria-label') }; }"""
    _INK = """() => { const f = typeof serializeFlip === 'function' ? serializeFlip({}).frames[0] : serializeSkribl().frames[0];
        return (f.strokes || []).length; }"""
    _ANY = """() => { const a = document.querySelector('[data-paper-any]'); if (!a) return null;
        const r = a.getBoundingClientRect(), x = r.left + r.width / 2, y = r.top + r.height / 2, hit = document.elementFromPoint(x, y);
        const dot = a.querySelector('.paper-dot'), i = a.querySelector('input[type="color"]');
        return { name: a.textContent.trim(), w: r.width, h: r.height, reach: !!hit && a.contains(hit), input: !!i && hit === i,
                 bg: getComputedStyle(dot).backgroundImage, on: a.classList.contains('is-on'),
                 ink: getComputedStyle(a.querySelector('.paper-name')).color }; }"""
    # The empty canvas's words and papers: cleared (faded and out of reach) or shown.
    _CLEAR = """() => { const p = document.querySelector('[data-paper-pick]'), h = p.closest('.canvas-empty-hint'), cs = getComputedStyle(h);
        return { clear: h.classList.contains('is-picked') && +cs.opacity === 0, shown: +cs.opacity === 1 && !h.classList.contains('hidden'),
                 picked: h.classList.contains('is-picked'), opacity: cs.opacity }; }"""

    def _at(st, name):
        return next(o for o in st["opts"] if o["name"] == name)

    def _pressed(st):
        return [o["pressed"] for o in st["opts"]] if st else None

    def _laid(colour, px):
        # The words' ink as painted: see-through, laid on the ground under it.
        m = re.findall(r"[\d.]+", colour or "")
        if len(m) < 3 or px is None:
            return None
        c, a = [float(v) for v in m[:3]], (float(m[3]) if len(m) > 3 else 1.0)
        return tuple(c[i] * a + px[i] * (1 - a) for i in range(3))

    for label, path in SURFACES:
        pg = browser.new_page(viewport=_PVP, color_scheme="dark")
        browsing.goto(pg, BASE, path, settle=400)
        st = pg.evaluate(_PICK)
        ok = (bool(st) and [o["name"] for o in st["opts"]] == ["Dark", "Paper", "White"]
              and [o["hex"] for o in st["opts"]] == [DARK_GROUND, PAPER, WHITE]
              and st["say"] == "Everyone sees it on this paper" and st["group"] == "group:Paper")
        check(f"{label}: a new drawing's empty canvas says its papers under its words: Dark, Paper and White, "
              f"and \"Everyone sees it on this paper\"", ok, json.dumps(st)[:500])
        check(f"{label}: ...in the dark theme the dark canvas is ringed, alone; each paper painted where it is (the "
              f"page's own hit at its middle) and the line under them a line high",
              ok and _pressed(st) == ["true", "false", "false"] and all(o["reach"] for o in st["opts"])
              and st["sayH"] >= 13, json.dumps(st)[:500])
        if not ok:
            # Without the row the rest asks nothing it can answer: red once, above.
            pg.close()
            continue
        # THE RAINBOW, FOURTH (the owner, Dec 12: "one of the choices should be the rainbow choose a color
        # circle"): named Color, the drawer's own rainbow (.bg-custom's look), a finger's room, on the canvas.
        an = pg.evaluate(_ANY)
        check(f"{label}: the fourth choice is the drawer's rainbow, named Color: its own look, a finger's 44px, "
              f"painted where it is, its picker the choice itself",
              bool(an) and an["name"] == "Color" and "conic-gradient" in an["bg"] and an["w"] >= 44 and an["h"] >= 44
              and an["reach"] and an["input"], json.dumps(an))
        # THE WORDS READ AS PAINTED ON EACH PAPER: each put on through the drawer, which leaves them in view.
        reads = {}
        for name, hexc in (("Dark", DARK_GROUND), ("Paper", PAPER), ("White", WHITE)):
            if name != "Dark":
                pg.evaluate("(c) => document.querySelector(`#bgGroup .bg-swatch[data-bg=\"${c}\"]`).click()", hexc)
                pg.wait_for_timeout(250)
            gst = ground(pg, label)
            st = pg.evaluate(_PICK)
            an = pg.evaluate(_ANY) or {}
            inks = [_laid(c, gst["px"]) for c in [o["ink"] for o in st["opts"]] + [st["sayInk"], an.get("ink")]]
            reads[name] = round(min(ratio(i, gst["px"]) for i in inks), 2) if all(inks) else None
        check(f"{label}: the papers' names, Color and the line read 4.5:1 or more as painted, on each of the three "
              f"(the mock's 5.8 on the dark canvas, 5.7 on Paper)",
              all(v is not None and v >= 4.5 for v in reads.values()), json.dumps(reads))
        # THE RING IS THE DRAWER'S: navy, which the row does not carry, rings none; White rings White; a colour
        # of the drawer's own picker rings the rainbow, alone.
        pg.evaluate("() => document.querySelector('#bgGroup .bg-swatch[data-bg=\"#1a1a2e\"]').click()")
        pg.wait_for_timeout(200)
        p_navy = _pressed(pg.evaluate(_PICK)) + [(pg.evaluate(_ANY) or {}).get("on")]
        pg.evaluate("(c) => document.querySelector(`#bgGroup .bg-swatch[data-bg=\"${c}\"]`).click()", WHITE)
        pg.wait_for_timeout(200)
        p_white = _pressed(pg.evaluate(_PICK)) + [(pg.evaluate(_ANY) or {}).get("on")]
        pg.evaluate("""() => { const i = document.getElementById('customBgInput'); i.value = '#ffd9e8';
            i.dispatchEvent(new Event('input', { bubbles: true })); }""")
        pg.wait_for_timeout(200)
        p_mine = _pressed(pg.evaluate(_PICK)) + [(pg.evaluate(_ANY) or {}).get("on")]
        check(f"{label}: the ring follows the drawer: navy picked there rings none, White rings White, and a colour "
              f"of its own picker rings the rainbow alone",
              p_navy == ["false", "false", "false", False] and p_white == ["false", "false", "true", False]
              and p_mine == ["false", "false", "false", True], f"navy {p_navy}; white {p_white}; its own {p_mine}")
        pg.close()
        # A TAP ON A PAPER puts the drawing on it as the drawer's own swatch does, and CLEARS THE CANVAS (the owner,
        # Dec 12: "once you select paper the canvas should clear"): the words and the papers go, out of reach, in
        # the first stroke's fade. Each on a page of its own, as a tap takes the papers away.
        for name, hexc in (("Paper", PAPER), ("White", WHITE)):
            pg = browser.new_page(viewport=_PVP, color_scheme="dark")
            browsing.goto(pg, BASE, path, settle=400)
            o = _at(pg.evaluate(_PICK), name)
            pg.mouse.click(o["x"], o["y"])
            pg.wait_for_timeout(600)
            gst = ground(pg, label)
            st = pg.evaluate(_PICK)
            gone = pg.evaluate(_CLEAR)
            check(f"{label}: a tap on {name} puts the drawing on it as the drawer's own swatch does (painted, held, "
                  f"lit, saved), rings it alone, draws nothing, and clears the canvas: the words and the papers gone, "
                  f"out of reach",
                  on(gst, hexc) and _pressed(st) == [str(o["name"] == name).lower() for o in st["opts"]]
                  and pg.evaluate(_INK) == 0 and gone["clear"] and not any(o["reach"] for o in st["opts"])
                  and all(o["vis"] == "hidden" for o in st["opts"]), f"{gst}; pressed {_pressed(st)}; {gone}")
            if name == "White":
                # ...AND THEY COME BACK WITH AN EMPTY CANVAS AGAIN: a line drawn, and undone to nothing.
                cv = pg.locator("#canvas" if label == "Pad" else "#pad").bounding_box()
                pg.mouse.move(cv["x"] + cv["width"] * 0.2, cv["y"] + cv["height"] * 0.15)
                pg.mouse.down()
                for i in range(1, 10):
                    pg.mouse.move(cv["x"] + cv["width"] * (0.2 + 0.05 * i), cv["y"] + cv["height"] * 0.15)
                pg.mouse.up()
                pg.wait_for_timeout(500)
                pg.click("#undoBtn" if label == "Pad" else "#undo")
                pg.wait_for_timeout(700)
                back = pg.evaluate(_CLEAR)
                st = pg.evaluate(_PICK)
                check(f"{label}: ...and a line drawn and undone to nothing brings the words and the papers back, "
                      f"White still ringed",
                      not back["clear"] and back["shown"] and all(o["reach"] for o in st["opts"])
                      and _pressed(st) == ["false", "false", "true"], f"{back}; pressed {_pressed(st)}")
            pg.close()
        # A PICK IS THE PERSON'S: Paper tapped in the dark theme stays through light and back, as a drawer pick does.
        pg = browser.new_page(viewport=_PVP, color_scheme="dark")
        browsing.goto(pg, BASE, path, settle=400)
        o = _at(pg.evaluate(_PICK), "Paper")
        pg.mouse.click(o["x"], o["y"])
        pg.wait_for_timeout(250)
        theme(pg, "light")
        st_l = ground(pg, label)
        theme(pg, "dark")
        st_d = ground(pg, label)
        check(f"{label}: Paper tapped there in the dark theme is the person's, kept through light and back",
              on(st_l, PAPER) and on(st_d, PAPER), f"in light {st_l}; back in dark {st_d}")
        pg.close()
        # ANY COLOR: a colour picked with the rainbow is the drawer's own custom colour (painted, held, its
        # rainbow lit, saved), the person's through a theme switch, and the canvas clears once it is set.
        pg = browser.new_page(viewport=_PVP, color_scheme="dark")
        browsing.goto(pg, BASE, path, settle=400)
        pg.evaluate("""() => { const i = document.querySelector('[data-paper-any] input[type="color"]'); if (!i) return; i.value = '#ffd9e8';
            i.dispatchEvent(new Event('input', { bubbles: true })); i.dispatchEvent(new Event('change', { bubbles: true })); }""")
        pg.wait_for_timeout(600)
        mine = ground(pg, label)
        gone = pg.evaluate(_CLEAR)
        theme(pg, "light")
        mine_l = ground(pg, label)
        theme(pg, "dark")

        def _mine(g):
            return near(g["px"], "#ffd9e8") and g["bg"] == "#ffd9e8" and g["lit"] == ["custom"] and g["saved"] == "#ffd9e8"
        check(f"{label}: a colour picked with the rainbow is the drawer's own (painted, held, its rainbow lit, saved), "
              f"the person's through a switch to light, and the canvas clears",
              _mine(mine) and _mine(mine_l) and gone["clear"] and (pg.evaluate(_ANY) or {}).get("on"),
              f"{mine}; in light {mine_l}; {gone}")
        pg.close()
        # A STROKE THAT STARTS ON A PAPER IS A STROKE: drawn where it began, the paper left as it was, and the
        # first stroke takes the papers away with the words, out of reach and out of the keyboard's order.
        pg = browser.new_page(viewport=_PVP, color_scheme="dark")
        browsing.goto(pg, BASE, path, settle=400)
        o = _at(pg.evaluate(_PICK), "Dark")
        pg.mouse.move(o["x"], o["y"])
        pg.mouse.down()
        for i in range(1, 13):
            pg.mouse.move(o["x"] + i * 12, o["y"] + (i % 3) * 3)
        pg.mouse.up()
        pg.wait_for_timeout(600)
        st = pg.evaluate(_PICK)
        after = ground(pg, label)
        n = pg.evaluate(_INK)
        check(f"{label}: a stroke that starts on a paper is drawn, from its first point, and picks nothing",
              n >= 12 and on(after, DARK_GROUND), f"{n} points; {after}")
        check(f"{label}: ...and the first stroke takes the papers away with the words: hidden, out of reach where "
              f"they were and out of the keyboard's order",
              st["hidden"] and not any(o["reach"] for o in st["opts"]) and all(o["vis"] == "hidden" for o in st["opts"]),
              json.dumps(st)[:500])
        pg.close()
        # A SCRIBBLE THAT ENDS ON THE PAPER IT BEGAN ON is a stroke too, never a pick: its lift is on that
        # paper, and so is the click a browser may send after it.
        pg = browser.new_page(viewport=_PVP, color_scheme="dark")
        browsing.goto(pg, BASE, path, settle=400)
        o = _at(pg.evaluate(_PICK), "Paper")
        pg.mouse.move(o["x"], o["y"])
        pg.mouse.down()
        for dx, dy in ((8, 3), (16, 10), (10, 18), (2, 12), (0, 4), (0, 0)):
            pg.mouse.move(o["x"] + dx, o["y"] + dy)
        pg.mouse.up()
        pg.wait_for_timeout(500)
        loop = ground(pg, label)
        n = pg.evaluate(_INK)
        check(f"{label}: a scribble that starts and ends on Paper is drawn and picks nothing (the dark canvas stays)",
              n >= 5 and on(loop, DARK_GROUND), f"{n} points; {loop}")
        pg.close()
        # THE PAPERS ARE THE PEN'S: another tool (the Eraser here; Flip's Fill and Stamp, which land where you
        # tap, are tools as it is) and Text open take them out of the way and out of reach, the words staying;
        # the pen, and Text closed, bring them back.
        pg = browser.new_page(viewport=_PVP, color_scheme="dark")
        browsing.goto(pg, BASE, path, settle=400)

        def _aside():
            st = pg.evaluate(_PICK)
            return bool(st) and not st["hidden"] and all(not o["reach"] and o["vis"] == "hidden" for o in st["opts"])

        def _back():
            st = pg.evaluate(_PICK)
            return bool(st) and all(o["reach"] and o["vis"] == "visible" for o in st["opts"])
        pg.click("#eraserToolBtn")
        pg.wait_for_timeout(450)
        a_eraser = _aside()
        pg.click("#penToolBtn")
        pg.wait_for_timeout(450)
        b_pen = _back()
        # Text, chosen as a person chooses it (the Shape tool's own row, as verify_text chooses it).
        pg.evaluate("() => document.querySelector('#shapeSeg [data-shape=\"text\"]').click()")
        pg.wait_for_timeout(450)
        a_text = _aside()
        pg.click("#penToolBtn")
        pg.wait_for_timeout(450)
        b_text = _back()
        check(f"{label}: the papers are the pen's: the Eraser picked, they step out of the way and out of reach "
              f"(the words staying), the pen brings them back; Text chosen, the same, and back with the pen",
              a_eraser and b_pen and a_text and b_text,
              json.dumps({"eraser": a_eraser, "pen": b_pen, "text": a_text, "pen again": b_text}))
        pg.close()
        # THE LENS SEES THE DRAWING (the owner, Dec 16, on a phone, of the eyedropper's lens on the empty
        # canvas's words: "Nothing shows through the eyedropper? It's just black"). The lens shows the
        # drawing, and the words and papers float over it, not in it: while it is out they step back (the
        # words faded; the papers faded and out of reach), so a tap where a paper was moves the lens and picks
        # no paper (it picked Paper: the Pad's lens stayed out over it, Flip's pick ended), and Cancel brings
        # them back. A touch phone, as the owner's.
        _tc = browser.new_context(viewport={"width": 402, "height": 874}, is_mobile=True, has_touch=True,
                                  color_scheme="dark")
        pg = _tc.new_page()
        browsing.goto(pg, BASE, path, settle=400)
        browsing.pad_drawer(pg, "draw", settle=500)
        pg.tap("#eyedropperBtn")
        pg.wait_for_timeout(700)   # past the words' own fade (0.3s)
        _LENS = """() => { const l = document.querySelector('.eyedropper-lens');
            const h = document.querySelector('[data-paper-pick]').closest('.canvas-empty-hint');
            const r = l && !l.hidden ? l.getBoundingClientRect() : null;
            return { out: !!r, at: r ? [Math.round(r.left), Math.round(r.top)] : null,
                     words: +getComputedStyle(h).opacity }; }"""
        l_armed = pg.evaluate(_LENS)
        st = pg.evaluate(_PICK)
        gone = bool(st) and all(not o["reach"] and o["vis"] == "hidden" for o in st["opts"])
        _p = _at(st, "Paper")
        pg.touchscreen.tap(_p["x"], _p["y"])
        pg.wait_for_timeout(500)
        l_tap = pg.evaluate(_LENS)
        # The ground as painted, read while the lens is out: the drawer is veiled, so the canvas is on the
        # screen (with the drawer back, a phone scrolls it up past the top). A pick that ended has no canvas
        # there to read, and says so as None.
        try:
            px_tap = painted(pg, label)
        except Exception:
            px_tap = None
        if l_tap["out"]:
            pg.tap(".eyedropper-pill-cancel")
        pg.wait_for_timeout(700)
        l_off = pg.evaluate(_LENS)
        g_off = pg.evaluate(_GROUND_STATE)
        back = _back()
        check(f"{label}: the lens sees the drawing: out on an empty canvas, the words and papers step back (faded, "
              f"the papers out of reach); a tap where Paper was moves the lens and picks no paper; Cancel brings "
              f"them back on the dark canvas",
              l_armed["out"] and l_armed["words"] == 0 and gone and l_tap["out"] and l_tap["at"] != l_armed["at"]
              and near(px_tap, DARK_GROUND) and not l_off["out"] and l_off["words"] == 1 and back
              and g_off["bg"] == DARK_GROUND and g_off["lit"] == [DARK_GROUND] and g_off["saved"] == DARK_GROUND,
              json.dumps({"armed": l_armed, "papers gone": gone, "after the tap": l_tap, "painted": px_tap,
                          "cancelled": l_off, "papers back": back, "ground": [g_off["bg"], g_off["saved"]]}))
        _tc.close()
        # ...AND NOT OVER A PHOTO: a photo on the canvas covers its paper, so the papers step aside while one is
        # on (out of sight and out of reach) and come back when it is removed. Main red after #1301: over a photo
        # they sat on the middle of the canvas, where verify_photoblur reads the photo's edge, and said a paper
        # was what everyone sees.
        pg = browser.new_page(viewport=_PVP, color_scheme="dark")
        browsing.goto(pg, BASE, path, settle=400)
        import io as _pio
        from PIL import Image as _PImage
        _png = _pio.BytesIO()
        _PImage.new("RGB", (64, 48), (200, 120, 60)).save(_png, format="PNG")
        pg.set_input_files("#photoInput" if label == "Pad" else "#imageInput",
                           files=[{"name": "photo.png", "mimeType": "image/png", "buffer": _png.getvalue()}])
        pg.wait_for_function("() => document.getElementById('photoUploadBtn').classList.contains('loaded')", timeout=8000)
        pg.wait_for_timeout(450)
        st = pg.evaluate(_PICK)
        a_photo = bool(st) and all(not o["reach"] and o["vis"] == "hidden" for o in st["opts"])
        # The bin asks first (lib/pendingcards.js): a tap arms it, the second removes the photo.
        pg.evaluate("() => { const bin = document.getElementById('photoRemove'); bin.click(); bin.click(); }")
        pg.wait_for_function("() => !document.getElementById('photoUploadBtn').classList.contains('loaded')", timeout=8000)
        pg.wait_for_timeout(450)
        b_photo = _back()
        check(f"{label}: ...and not over a photo: one put on the empty canvas covers its paper, so the papers step "
              f"out of sight and out of reach, and come back when it is removed",
              a_photo and b_photo, json.dumps({"photo": a_photo, "removed": b_photo, "words": not st["hidden"]}))
        pg.close()
        # A BLANK CANVAS FOLLOWS THE THEME, and the ring with it.
        pg = browser.new_page(viewport=_PVP, color_scheme="light")
        browsing.goto(pg, BASE, path, settle=400)
        p_light = _pressed(pg.evaluate(_PICK))
        theme(pg, "dark")
        p_dark = _pressed(pg.evaluate(_PICK))
        check(f"{label}: in the light theme Paper is ringed, and when the blank canvas follows a switch to dark, "
              f"the ring goes with it to Dark",
              p_light == ["false", "true", "false"] and p_dark == ["true", "false", "false"],
              f"light {p_light}; after the switch {p_dark}")
        pg.close()
        # A FINGER'S ROOM, on a touch phone: a tap picks, a finger's stroke from a paper draws and moves no page.
        pg = browser.new_page(viewport={"width": 402, "height": 874}, is_mobile=True, has_touch=True,
                              device_scale_factor=2, color_scheme="light")
        browsing.goto(pg, BASE, path, settle=400)
        st = pg.evaluate(_PICK)
        an = pg.evaluate(_ANY)
        check(f"{label}: on a touch phone each paper and the rainbow is a finger's 44px or more, all four on the canvas",
              bool(st) and all(o["w"] >= 44 and o["h"] >= 44 and o["reach"] for o in st["opts"])
              and bool(an) and an["w"] >= 44 and an["h"] >= 44 and an["reach"],
              json.dumps([(o["name"], round(o["w"]), round(o["h"]), o["reach"]) for o in (st or {}).get("opts", [])]
                         + [(an or {}).get("name"), (an or {}).get("reach")]))
        cdp = pg.context.new_cdp_session(pg)

        def _touch(kind, pts):
            cdp.send("Input.dispatchTouchEvent", {"type": kind, "touchPoints": [
                {"x": x, "y": y, "id": 1, "radiusX": 4, "radiusY": 4, "force": 0.5} for x, y in pts]})
        o = _at(st, "White")
        _touch("touchStart", [(o["x"], o["y"])])
        pg.wait_for_timeout(60)
        _touch("touchEnd", [])
        pg.wait_for_timeout(400)
        tapped = ground(pg, label)
        tap_clear = pg.evaluate(_CLEAR)["clear"]
        pg.close()
        # The finger's stroke on a page of its own: the tap above took the papers away.
        pg = browser.new_page(viewport={"width": 402, "height": 874}, is_mobile=True, has_touch=True,
                              device_scale_factor=2, color_scheme="light")
        browsing.goto(pg, BASE, path, settle=400)
        pg.evaluate("(c) => document.querySelector(`#bgGroup .bg-swatch[data-bg=\"${c}\"]`).click()", WHITE)
        pg.wait_for_timeout(200)
        cdp = pg.context.new_cdp_session(pg)
        o = _at(pg.evaluate(_PICK), "Paper")
        _touch("touchStart", [(o["x"], o["y"])])
        for i in range(1, 15):
            _touch("touchMove", [(o["x"] + i * 9, o["y"] - i * 6)])
            pg.wait_for_timeout(16)
        _touch("touchEnd", [])
        pg.wait_for_timeout(600)
        drawn = ground(pg, label)
        n = pg.evaluate(_INK)
        moved = pg.evaluate("() => [scrollX, scrollY, visualViewport.scale]")
        check(f"{label}: on a touch phone a tap on White picks it and clears the canvas, and a finger's stroke from "
              f"Paper draws and picks nothing, the page not scrolled or zoomed",
              on(tapped, WHITE) and tap_clear and on(drawn, WHITE) and n >= 12 and moved == [0, 0, 1],
              f"tap {tapped}, cleared {tap_clear}; stroke {n} points, {drawn}; page {moved}")
        pg.close()

    # NOT WHERE THE PAPER IS NOT THE DRAWING'S OWN QUESTION: a face, a wrapping paper, a tune, letters.
    for q in ("compose=1&face=1", "compose=1&paper=1", "compose=1&tune=1", "letters=1"):
        pg = browser.new_page(viewport=_PVP, color_scheme="dark")
        pg.goto(BASE + "/skribl-pad?" + q, wait_until="domcontentloaded")
        n = pg.evaluate("() => document.querySelectorAll('[data-paper-pick]').length")
        check(f"Pad ?{q}: no papers on its empty canvas, the paper not being the drawing's own question there",
              n == 0, f"{n} rows")
        pg.close()

    print("\nTHEME — one setting, shared by the two surfaces")
    page = browser.new_page(viewport={"width": 1000, "height": 900})
    browsing.goto(page, BASE, "/skribl-pad")
    page.evaluate("() => window.SkriblTheme.set('light')")
    browsing.goto(page, BASE, "/flip")
    check("light chosen on Pad is light on Flip",
          page.evaluate("() => document.documentElement.getAttribute('data-theme')") == "light",
          "Tips is one setting for both editors and so is this — being asked "
          "twice for the same preference is being asked once too often")
    page.evaluate("() => window.SkriblTheme.set('dark')")
    page.wait_for_timeout(200)
    check("...and turning it off on Flip turns it off (dark, said out loud)",
          page.evaluate("() => document.documentElement.getAttribute('data-theme')") == "dark"
          and page.evaluate(f"() => localStorage.getItem('{KEY}')") == "dark")

    print("\nTHEME — a host's page with Skribl's boot: dark said out loud, and every theme-color meta follows")
    # After v330 (Settings at /social): a host includes the boot partial in
    # its own <head> (docs/INTEGRATION.md, "Skribl's theme on your pages") and
    # may key TWO theme-color metas by media, as the site does, so the bar is
    # the device's own until a script runs. The boot stamps "light" or "dark"
    # and says the chosen ground in every meta that carries both grounds,
    # whichever the device picks; a meta without them is the host's and is
    # left alone. The boot is read off a page that renders it (the Pad), and
    # served inside a host page at this server's origin, so the choice it
    # reads is this origin's.
    import urllib.request as _ur2
    with _ur2.urlopen(BASE + "/skribl-pad", timeout=15) as _r:
        _pad_html = _r.read().decode("utf-8", "replace")
    _boot = next((b for b in re.findall(r"<script nonce=\"[^\"]*\">(.*?)</script>", _pad_html, re.S)
                  if KEY in b and "prefers-color-scheme" in b), None)
    check("the boot is in the Pad's page, inline, reading the key", bool(_boot), "no inline script reading the key")
    _HOST = ('<!doctype html><html><head><meta charset="utf-8">'
             '<meta name="theme-color" content="#fbfcfd" media="(prefers-color-scheme: light)" data-light="#fbfcfd" data-dark="#0b0d12">'
             '<meta name="theme-color" content="#0b0d12" media="(prefers-color-scheme: dark)" data-light="#fbfcfd" data-dark="#0b0d12">'
             '<meta name="theme-color" content="#123456" media="print">'
             '<script>' + (_boot or "") + '</script></head><body><p>a host</p></body></html>')
    _GROUND = {"light": "#fbfcfd", "dark": "#0b0d12"}
    _hosted = []
    for _os, _stored, _want in (("light", "dark", "dark"), ("dark", "light", "light"), ("light", None, "light"),
                                ("dark", None, "dark"), ("dark", "system", "dark")):
        _hp = browser.new_page(viewport={"width": 800, "height": 600}, color_scheme=_os)
        if _stored:
            _hp.add_init_script(f"try {{ localStorage.setItem('{KEY}', '{_stored}'); }} catch (e) {{}}")
        _hp.route(BASE + "/__verify_theme_host", lambda route: route.fulfill(status=200, content_type="text/html", body=_HOST))
        _hp.goto(BASE + "/__verify_theme_host", wait_until="domcontentloaded")
        _st = _hp.evaluate("""() => { const ms = [...document.querySelectorAll('meta[name=theme-color]')];
            const used = ms.find(m => !m.media || matchMedia(m.media).matches);
            return { attr: document.documentElement.getAttribute('data-theme'), metas: ms.map(m => m.content),
                     used: used ? used.content : null }; }""")
        _ok = (_st["attr"] == _want and _st["metas"][:2] == [_GROUND[_want]] * 2 and _st["used"] == _GROUND[_want]
               and _st["metas"][2] == "#123456")
        _hosted.append((_ok, f"device {_os}, stored {_stored or 'nothing'}: {_st}"))
        _hp.close()
    check("a host page's boot stamps light or dark as chosen (System, or nothing, the device), and both of its"
          " media-keyed theme-color metas say the chosen ground, whichever the device picks; its own meta is left alone",
          all(o for o, _ in _hosted), "; ".join(w for _, w in _hosted))

    print("\nTHEME — the player follows the URL when it is embedded, and only then")
    # v288, the owner's call: an EMBEDDED player follows its host, and the URL
    # beats everything else; v292: bare, it follows the OS like every page. An in-post box reads the host's tokens (verify_
    # inline pins that); an iframed /s/<id> cannot see the host's attribute or
    # its storage, so the host passes ?theme=light|dark and the boot script
    # stamps it before first paint. The player page never carried the boot
    # script or the light ramp before, so every line here was red on v287.
    import json as _json
    import urllib.request as _ur
    _req = _ur.Request(BASE + "/api/skribls", method="POST",
                       data=_json.dumps({"frames": [{"strokes": [], "strokeGroups": [],
                                                     "background": {"color": "#101418"}}],
                                         "title": "Theme fixture"}).encode(),
                       headers={"Content-Type": "application/json"})
    with _ur.urlopen(_req, timeout=15) as _r:
        _pid = _json.loads(_r.read())["id"]
    _player = "/s/" + _pid

    def _attr(pg_):
        return pg_.evaluate("() => document.documentElement.getAttribute('data-theme')")

    def _body_lum(pg_):
        return lum(parse(pg_.evaluate("() => getComputedStyle(document.body).backgroundColor")))

    # Every page here is opened with an OS set to LIGHT: bare, it follows the
    # OS since v292 — so the bare case reads light, and the parameter cases
    # show the URL winning over both the OS and the stored choice.
    for _q, _want, _why in (("", "light", "no parameter: follows the OS, which says light"),
                            ("?theme=light", "light", "the host said light"),
                            ("?theme=banana", "light", "an unknown value is ignored, and the OS is followed"),
                            ("?theme=dark", "dark", "the host said dark on a light OS"),
                            ("?theme=light&x=1", "light", "the parameter is read wherever it sits")):
        pg3 = browser.new_page(viewport={"width": 1000, "height": 900}, color_scheme="light")
        pg3.goto(BASE + _player + _q, wait_until="load")
        pg3.wait_for_timeout(600)
        check(f"player {_q or '(bare)'}: {_why}", _attr(pg3) == _want,
              f"data-theme={_attr(pg3)!r}")
        if _want == "light":
            check(f"player {_q}: ...and the chrome is actually light",
                  _body_lum(pg3) > 150, f"body luminance {_body_lum(pg3):.0f}")
        pg3.close()

    # The URL beats a stored preference — for an embed the HOST decides.
    pg3 = browser.new_page(viewport={"width": 1000, "height": 900})
    pg3.goto(BASE + "/skribl-pad", wait_until="load")
    pg3.wait_for_timeout(500)
    pg3.evaluate(f"() => localStorage.setItem('{KEY}', 'light')")
    pg3.goto(BASE + _player + "?theme=dark", wait_until="load")
    pg3.wait_for_timeout(600)
    check("player ?theme=dark overrides a stored light preference",
          _attr(pg3) == "dark", f"data-theme={_attr(pg3)!r}")
    pg3.goto(BASE + _player, wait_until="load")
    pg3.wait_for_timeout(600)
    check("...and without the parameter the stored preference is back",
          _attr(pg3) == "light", f"data-theme={_attr(pg3)!r}")
    pg3.close()

    # THE PAGES THAT ALSO LOAD lib/theme.js (v315). The player above does not,
    # which is why every row there was green while theme.js's own apply(get())
    # at load undid the parameter a moment later on every page that does --
    # including the compose Pad a host iframes. Sampled after that script has
    # run, with a stored DARK the URL must beat.
    pg4 = browser.new_page(viewport={"width": 1000, "height": 900}, color_scheme="dark")
    pg4.goto(BASE + "/skribl-pad", wait_until="load")
    pg4.evaluate(f"() => localStorage.setItem('{KEY}', 'dark')")
    for _path in ("/skribl-pad", "/flip", "/gallery", "/library", "/skribl-pad?compose=1"):
        _u = _path + ("&" if "?" in _path else "?") + "theme=light"
        pg4.goto(BASE + _u, wait_until="load")
        pg4.wait_for_function("() => !!window.SkriblTheme", timeout=10000)
        pg4.wait_for_timeout(300)
        check(f"{_u}: the URL still wins after lib/theme.js has run",
              _attr(pg4) == "light", f"data-theme={_attr(pg4)!r} with 'dark' stored")
    pg4.evaluate("() => window.SkriblTheme.set('dark')")
    check("...and a choice made in the menu beats the URL for the rest of the page",
          _attr(pg4) == "dark", f"data-theme={_attr(pg4)!r}")
    pg4.close()

    # No flash: light lands with every script file blocked, so it was the
    # inline boot and not something deferred.
    naked3 = browser.new_page(viewport={"width": 1000, "height": 900})
    naked3.route(SCRIPT_FILE, lambda route: route.abort())
    naked3.goto(BASE + _player + "?theme=light", wait_until="domcontentloaded")
    check("player ?theme=light is applied with EVERY script file blocked",
          _attr(naked3) == "light", "the embed would flash dark before going light")
    naked3.close()

    print("\nTHEME — the timeline and the Restart view follow the theme (owner, light theme)")
    # lib/loopwave.js painted the loop detail's waveform ground as a literal
    # '#161a22' -- dark --surface-well -- in every theme, so in light mode Loop
    # Detail was a black slab inside a light drawer. Its job went to the
    # timeline (lib/musictimeline.js) and the Restart view (lib/musicrestart.js)
    # in step 2: the one paints its song's ground with --menu-card, read when it
    # paints; the other sits on --menu-paper, a CSS background. So a page that
    # opens light must show both light, and a page switched from dark to light
    # must repaint, which is the part a token read once could get wrong. Read
    # off the screen, both editors, where only each one's own ground shows: the
    # timeline's song past the loop's end, in its top band (no waveform reaches
    # it and no beat is marked), and the Restart view's corner under its
    # waveform. The colour most of the timeline shows is the drawer's paper
    # around it, which follows the theme whatever the canvas does, so it was
    # green with the song painted in a colour read once and kept.
    import io as _io, math as _math, struct as _struct, wave as _wave
    _b = _io.BytesIO()
    with _wave.open(_b, "wb") as _w:
        _w.setnchannels(1); _w.setsampwidth(2); _w.setframerate(8000)
        _w.writeframes(b"".join(_struct.pack("<h", int(6000 * _math.sin(i / 9))) for i in range(8000 * 6)))
    _WAV = _b.getvalue()
    def _spot(q, sel, fx, fy):
        """The colour on screen at a point of `sel`: fx from its left (from its
        right when negative), fy from its top (from its bottom when negative)."""
        q.evaluate("(s) => document.querySelector(s).scrollIntoView({ block: 'center' })", sel)
        q.wait_for_timeout(250)
        bb = q.locator(sel).bounding_box()
        x = bb["x"] + (fx if fx >= 0 else bb["width"] + fx)
        y = bb["y"] + (fy if fy >= 0 else bb["height"] + fy)
        png = q.screenshot(clip={"x": x - 2, "y": y - 2, "width": 5, "height": 5})
        return q.evaluate(_PIXEL, base64.b64encode(png).decode())
    for _nm, _route in (("Pad", "/skribl-pad"), ("Flip", "/flip")):
        for _how in ("opened light", "switched from dark"):
            _q = browser.new_page(viewport={"width": 1000, "height": 1100},
                                  color_scheme="dark" if _how == "switched from dark" else "light")
            _q.goto(BASE + _route + ("?theme=light" if _how == "opened light" else ""), wait_until="load")
            _q.wait_for_timeout(700)
            _q.evaluate("() => window.SkriblHints && window.SkriblHints.hide()")
            browsing.pad_drawer(_q, "music")
            _q.set_input_files("#musicInput", {"name": "t.wav", "mimeType": "audio/wav", "buffer": _WAV})
            _q.wait_for_function("() => typeof currentAudioBuffer !== 'undefined' && !!currentAudioBuffer", timeout=20000)
            _q.evaluate("() => { const t = document.querySelector('#musicDoors .dp-tile[data-dp=\"restart\"]');"   # the Restart door, open
                        " if (t && t.getAttribute('aria-expanded') !== 'true') t.click(); }")
            _q.wait_for_timeout(500)
            _q.evaluate("() => { trimStart = 2.5; trimEnd = 3.5; updateTrimUI(); }")
            _q.wait_for_timeout(500)
            if _how == "switched from dark":
                _dark = _spot(_q, "#musicTlStage", -10, 37)
                _q.evaluate("() => window.SkriblTheme.set('light')")
                _q.wait_for_timeout(400)
            _tl, _rv = _spot(_q, "#musicTlStage", -10, 37), _spot(_q, "#musicRestart", 8, -4)
            check(f"{_nm}, {_how}: the timeline's song and the Restart view are light grounds, not dark slabs",
                  lum(_tl) > 150 and lum(_rv) > 150
                  and (_how == "opened light" or lum(_dark) < 100),
                  f"timeline {_tl}, Restart view {_rv}" + (f", the timeline before the switch {_dark}"
                                                           if _how == "switched from dark" else "")
                  + " \u2014 lum over 150 wanted; a colour read once and kept goes stale on a switch")
            _q.close()

    print("\nTHEME — a browser that refuses storage still renders, and follows the OS")
    page2 = browser.new_page(viewport={"width": 1000, "height": 900}, color_scheme="light")
    page2.add_init_script("""
      Object.defineProperty(window, 'localStorage', {
        configurable: true,
        get() { throw new Error('SecurityError: storage is disabled'); }
      });
    """)
    errs = []
    page2.on("pageerror", lambda e: errs.append(str(e)))
    browsing.goto(page2, BASE, "/skribl-pad")
    check("a page whose localStorage throws on ACCESS still loads, following the OS (light here)",
          page2.evaluate("() => document.documentElement.getAttribute('data-theme')") == "light",
          "; ".join(errs[:2]) or "with no choice readable, the OS is the choice — in the boot AND the lib, or it flashes")
    check("...and the theme code did not throw",
          not [e for e in errs if "theme" in e.lower() or "storage is disabled" in e],
          "; ".join(errs[:2]))
    page2.close()
    page.close()
    browser.close()

print("\nTHEME — Flip's canvas edge is never a bright rim")
# The owner, switching a Paper drawing to the dark theme: a near-white rim
# round Flip's canvas. The ground was painted on the element (applyBg) and, by
# default, under its see-through grey border too, so the band showed Paper
# under 20% white: brighter than the Paper itself. It was mended by showing
# the page in the band; since "The edges" (Nov 15, B: Flip's canvas wears the
# Pad's) the band is transparent and the Paper fills it, the frame's ring at
# its edge, as the Pad's Paper runs to its edge. What the owner saw, a rim
# brighter than the drawing, is what is asked: read off the screen, the 2px
# band's screen pixels against the drawing's own ground just inside.
import io as _io
from PIL import Image as _Image
with sync_playwright() as _pr:
    _br = _pr.chromium.launch()
    for _scheme, _maxlum in (("dark", 120),):
        _cx = _br.new_context(viewport={"width": 402, "height": 874}, device_scale_factor=2,
                              color_scheme=_scheme, is_mobile=True, has_touch=True)
        _pg = _cx.new_page()
        browsing.goto(_pg, BASE, "/flip")
        _pg.wait_for_function("() => window.__skriblBoot && window.__skriblBoot.flip")
        _pg.evaluate("() => { if (window.SkriblHints) SkriblHints.hide(); setBg('#f4efe6'); }")
        _pg.wait_for_timeout(300)
        _r = _pg.evaluate("() => { const b = document.getElementById('pad').getBoundingClientRect();"
                          " return [b.left, b.top, b.width, b.height]; }")
        _shot = _Image.open(_io.BytesIO(_pg.screenshot(
            clip={"x": _r[0], "y": _r[1] + _r[3] / 2, "width": 12, "height": 2}))).convert("RGB")
        _lum = lambda q: 0.2126 * q[0] + 0.7152 * q[1] + 0.0722 * q[2]   # noqa: E731
        _band = [_shot.getpixel((_x, 1)) for _x in range(4)]   # the 2px band, four screen pixels at 2x
        _inside = _shot.getpixel((10, 1))                         # 5 CSS px in: the drawing's own ground
        check(f"{_scheme}: a Paper drawing's canvas edge is never a bright rim: no screen pixel of the 2px band round"
              " it is lighter than the Paper, and its outermost is a line darker than it",
              all(_lum(q) <= _lum(_inside) + 2 for q in _band) and _lum(_band[0]) < _lum(_inside) - 10,
              f"band {_band}, the drawing's ground {_inside}")
        _cx.close()
    _br.close()

# 5. A NEW DRAWING HAS THE THEME'S GROUND FROM ITS FIRST FRAME (Dec 20, found
# filming M1's mock of a first open): the Pad's canvas started on the dark
# ground in app.js and turned to Paper only when editor_draft.js ran, some
# fifty scripts later, so in the light theme it flashed black with Dark ringed
# as it came up, a quarter of a second on the slow phone. Every ground the
# canvas is GIVEN, and every paper the empty canvas's row rings, is recorded
# as it is set (a MutationObserver installed before the page parses, read
# after): the check paints nothing and reads no box, so it can neither help
# the flash along nor hide it. Flip, which already started on the theme's
# ground, is held to the same rule for its row.
_REC = """(() => { const g = [], r = []; window.__grounds = g; window.__rings = r;
  new MutationObserver(ms => { for (const m of ms) { const t = m.target;
    if (m.attributeName === 'style' && t.classList && t.classList.contains('canvas-wrap') && t.style.backgroundColor) g.push(t.style.backgroundColor);
    if (m.attributeName === 'aria-pressed' && t.hasAttribute && t.hasAttribute('data-paper') && t.getAttribute('aria-pressed') === 'true') r.push(t.getAttribute('data-paper').toLowerCase());
  } }).observe(document, { subtree: true, attributes: true, attributeFilter: ['style', 'aria-pressed'] }); })();"""
_DARK_RGB = "rgb(13, 15, 20)"   # #0d0f14, the dark canvas (lib/canvasground.js DARK)
with sync_playwright() as _pr:
    _br = _pr.chromium.launch()
    for _scheme in ("light", "dark"):
        for _ed, _path in (("pad", "/skribl-pad"), ("flip", "/flip")):
            _cx = _br.new_context(viewport={"width": 402, "height": 874}, color_scheme=_scheme,
                                  is_mobile=True, has_touch=True)
            _cx.add_init_script(_REC)
            _pg = _cx.new_page()
            browsing.goto(_pg, BASE, _path)
            _pg.wait_for_function(f"() => window.__skriblBoot && window.__skriblBoot.{_ed}")
            _pg.wait_for_timeout(300)
            _g = _pg.evaluate("() => window.__grounds")
            _r = _pg.evaluate("() => window.__rings")
            if _scheme == "light":
                if _ed == "pad":
                    check("light: a new drawing's Pad canvas is never given the dark ground on its way up, only Paper",
                          bool(_g) and _DARK_RGB not in _g, f"grounds given, in order: {_g}")
                check(f"light: the {_ed}'s empty-canvas row never rings Dark on its way up",
                      "#0d0f14" not in _r, f"papers rung, in order: {_r}")
            elif _ed == "pad":
                # The same record, shown able to see the dark ground: in the
                # dark theme it is the one a new drawing is given.
                check("dark: the same record sees the dark ground given to a new drawing's Pad canvas (the instrument reads it)",
                      _DARK_RGB in _g, f"grounds given, in order: {_g}")
            _cx.close()
    _br.close()

# 6. AND THE CANVAS'S EDGES FROM THE FIRST FRAME (Dec 20, the owner's iPhone,
# the Pad opened from the pencil: "it starts black and fades in paper fast").
# Until a script gave the canvas its ground, the light theme's Paper wore the
# dark canvas's vignette (40% black, 70px in), which on a phone reads as
# black, and swapped it for Paper's in a 0.3s box-shadow fade once app.js
# added light-bg. Read two ways, neither of which helps the motion along:
# with every script held back (the page as it is painted while they load),
# the canvas's computed edges must already be Paper's, the same as once it
# is up; and on a real open, standalone and as the post box, the canvas
# must start no box-shadow transition at all (transitionrun events,
# recorded from before the page parses, read after). The dark theme's row
# shows the edges read are the theme's own: the dark canvas has its light
# line there. (Since later that night the edges are the line and the close
# shadow outside it, with no shade inside, on every ground.)
_TRANS = """(() => { const t = []; window.__edgeRuns = t;
  document.addEventListener('transitionrun', e => {
    if (e.target && e.target.classList && e.target.classList.contains('canvas-wrap') && e.propertyName === 'box-shadow') t.push(Math.round(e.elapsedTime * 1000));
  }, true); })();"""
_EDGES = ("() => { const s = getComputedStyle(document.querySelector('.canvas-wrap'));"
          " return s.boxShadow + ' | ink ' + s.getPropertyValue('--on-canvas-rgb').trim(); }")
with sync_playwright() as _pr:
    _br = _pr.chromium.launch()
    for _scheme in ("light", "dark"):
        _kw = dict(viewport={"width": 402, "height": 874}, color_scheme=_scheme, is_mobile=True, has_touch=True)
        _cx = _br.new_context(**_kw)
        _pg = _cx.new_page()
        _pg.route("**/*", lambda r: r.abort() if r.request.resource_type == "script" else r.continue_())
        _pg.goto(BASE + "/skribl-pad")
        _pg.wait_for_timeout(400)
        _held = _pg.evaluate(_EDGES)
        _cx.close()
        for _path in ("/skribl-pad", "/skribl-pad?compose=1"):
            _cx = _br.new_context(**_kw)
            _cx.add_init_script(_TRANS)
            _pg = _cx.new_page()
            browsing.goto(_pg, BASE, _path)
            _pg.wait_for_function("() => window.__skriblBoot && window.__skriblBoot.pad")
            _pg.wait_for_timeout(500)
            _up = _pg.evaluate(_EDGES)
            _runs = _pg.evaluate("() => window.__edgeRuns")
            _cx.close()
            if _scheme == "light":
                if _path == "/skribl-pad":
                    check("light: with every script held back, a new drawing's Pad canvas already wears Paper's edges and its words' dark ink, the same as once it is up",
                          _held == _up and "rgba(0, 0, 0, 0.22)" in _held, f"held back: {_held}; up: {_up}")
                check(f"light: the Pad's canvas starts no edge fade as it comes up ({_path})",
                      _runs == [], f"box-shadow transitions run: {len(_runs)}")
            elif _path == "/skribl-pad":
                check("dark: the dark canvas has its own light line, held back and up (the edges read are the theme's own)",
                      _held == _up and "rgba(255, 255, 255, 0.18)" in _held and "0.22)" not in _held, f"held back: {_held}; up: {_up}")
    _br.close()

bad = [r for r in results if not r[0]]
print(f"\n{'=' * 62}\n{len(results) - len(bad)}/{len(results)} passed"
      + ("" if not bad else "  FAILURES: " + ", ".join(n for _, n in bad)))
sys.exit(1 if bad else 0)
