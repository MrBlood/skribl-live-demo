"""Pad and Flip are two implementations of one product, and they drift.

THIS IS THE DIAGNOSIS SUITE. Nearly every fault this codebase has shipped
recently was the same failure, not four different ones: a change landed on one
surface and not the other. Documented instances, all found in production or by
a user rather than here:

  * `loadSkribl` restoring media — the MUSIC branch was split so drawer UI runs
    only on the editor; the PHOTO branch was not, and threw on every shared link
    carrying a photo.
  * Where "watch it" opens — Flip used an <a target="_blank">, Pad used a
    <button> doing location.href, so two of three paths opened a tab and one
    navigated the host's document away.
  * Script loading — every script in the editor template carried `defer`; not
    one in the Flip template did.
  * `skriblPostHeaders` is defined twice, once in app.js and once in flip.js.

The measurement underneath: app.js and flip.js share ZERO runs of six or more
identical lines, and yet define 57 functions with the same names. They are not
copies that fell out of sync — they are parallel implementations of the same
responsibilities, which is worse, because there is no diff that will ever show
you the divergence. Every fix has to be made twice and nothing checks the
second one.

None of this can be fixed by an assertion. What an assertion can do is make the
divergence a number that has to be looked at, and fail when a discipline the two
templates DO agree on quietly stops being shared.
"""
import pathlib
import re
import sys
from assertions import make_check

ROOT = pathlib.Path(__file__).resolve().parent.parent
STATIC = ROOT / "skribl" / "static"
TPL = ROOT / "skribl" / "templates" / "skribl"

results = []


check = make_check(results)


INCLUDE = re.compile(r"\{%\s*include\s+['\"]skribl/([\w.]+)['\"]")


def scripts(template, seen=None):
    """The template's script tags, and those of every partial it includes:
    a tag moved into a partial is still on the page."""
    seen = set() if seen is None else seen
    if template in seen:
        return []
    seen.add(template)
    text = (TPL / template).read_text(encoding="utf-8")
    tags = re.findall(r'<script src="[^"]*"[^>]*>', text)
    for part in INCLUDE.findall(text):
        tags += scripts(part, seen)
    return tags


# THE CANVAS'S EARLY LAYOUT (the calm open, part 2) needs two small libraries
# before the editor's column is read, so they load in the head and block it,
# beside the stylesheets: one partial, _skribl_fit_boot.html, the same in both
# editors. They and only they.
EARLY = ("lib/canvassizes.js", "lib/chromefit.js")
print("SURFACES — the two editors load their scripts the same way")
for tpl in ("skribl_editor.html", "skribl_flip.html"):
    tags = scripts(tpl)
    blocking = [t for t in tags
                if not re.search(r'\b(defer|async)\b|type="module"', t)]
    early = sorted(e for t in blocking for e in EARLY if f"'{e}'" in t)
    blocking = [t for t in blocking if not any(f"'{e}'" in t for e in EARLY)]
    check(f"{tpl}: every script tag is deferred, but the two the canvas's early layout needs in the head",
          not blocking and early == sorted(EARLY),
          f"{len(blocking)} of {len(tags)} block the parser: "
          + ", ".join(re.search(r"'([^']+)'", t).group(1)
                      for t in blocking[:3] if re.search(r"'([^']+)'", t))
          + " — the editor deferred all of its and Flip deferred none, which is "
            "the drift this suite exists for; the early layout's: " + (", ".join(early) or "none"))

print("\nSURFACES — how far apart app.js and flip.js have grown")
FN = re.compile(r"^\s{0,2}(?:async\s+)?function\s+([A-Za-z_$][\w$]*)\s*\(")
app_src = (STATIC / "app.js").read_text(encoding="utf-8")
flip_src = (STATIC / "flip.js").read_text(encoding="utf-8")
# THE PAD IS app.js AND ITS editor_*.js MODULES. The census read app.js alone,
# so every carve since v310 took the names it moved out of the count while
# both copies stayed: it read 41 when the Pad's whole surface shared 62 names
# with Flip, and the music preview carve would have hidden three more
# (startLoopPreview, startLoopPreviewNative, stopLoopPreview). A carve moves
# code; it does not remove a copy.
pad_src = [app_src] + [f.read_text(encoding="utf-8") for f in sorted(STATIC.glob("editor_*.js"))]
app_fns = {m.group(1) for src in pad_src for line in src.split("\n") if (m := FN.match(line))}
flip_fns = {m.group(1) for line in flip_src.split("\n") if (m := FN.match(line))}
shared = sorted(app_fns & flip_fns)

# A RATCHET, not a target of zero. Some overlap is legitimate — both surfaces
# genuinely draw strokes — and collapsing it is a redesign, not a cleanup. The
# number is here so that it goes DOWN over time and so that anyone adding the
# 58th parallel implementation has to change this line and think about why.
# 57 -> 58. The new shared name is startLoopPreviewNative — the native
# <audio> fallback for Preview Loop, reachable asynchronously when Web Audio
# cannot unlock — added to BOTH editors by the v210 review's F1 (Flip) after
# Pad got it in v209. That is exactly the "fix made twice" this ratchet exists
# to count, and it is counted honestly rather than hidden behind a different
# name in one file. The cure is the externalisation of the editor-only Web
# Audio loop into a shared lib (an old handoff's suggestion), which would take
# startWebAudioLoop, stopWebAudioLoop, webAudioLoopSongTime, and this
# fallback OUT of both files and move this number the right way.
# 58 -> 60. The two new shared names are _eraserSize and _brushWidth.
#
# THINKING ABOUT WHY, which is what this line is for. Both are four-line
# ADAPTERS, not parallel implementations: the eraser multiplier lives once in
# lib/erasersize.js and the brush curve once in lib/brushes.js, and each wrapper
# only reads its own surface's globals and delegates. The v213 work went the
# right way overall — erasersize, pressure, brushes, shapes, mirror, constrain,
# strokelayers, gridoverlay and selection are all single implementations shared
# by both files, and the eraser one replaced SEVEN copies of `size * 3`.
#
# The adapters are duplicated because the two surfaces name their state
# differently (`erase` against `erasing`, mouse/touch against Pointer Events).
# The alternative — having the libs reach for those globals themselves — would
# couple a shared module to two sets of variable names and is worse than a
# visible four-line wrapper.
#
# So this raise buys a large NET reduction in duplicated logic at the cost of
# two counted names, and it is counted honestly rather than hidden by giving
# the wrapper a different name in one file. The cure named in v211 (moving the
# Web Audio loop into a shared lib) is still the way to move this number down.
# 60 -> 62, RECOUNTED rather than raised: the census reads the Pad's whole
# surface now (above), and 62 is what it finds, after the music preview carve
# as before it.
# 62 -> 53, the right way at last, and by the cure v211 named: one music
# editor (lib/musicdrawer.js). Ten names left both files -- dragHandle,
# dragRangeWindow, dragZoomHandle, dragZoomPan, nudgeTrim, updateNudgeStepLabel,
# setLoopToDrawingLength, startLoopPreview, startLoopPreviewNative,
# syncZoomFocusButtons -- and one came in, resetMusicView, the same kind of
# one-line adapter as the four that stayed (stopLoopPreview, setCrossfadeUI,
# updateZoomPanSlider): each editor's typeof-guarded callers reach the shared
# drawer through it, and the drawer itself is written once.
# 53 -> 54, counted honestly: restoreClear. Flip's way back from a clear lived
# inside its Undo clear button's handler, where the census could not see it;
# New Skribl's Undo (the owner's Q4, lib/newundo.js) calls it too, so it has a
# name now, the Pad's name for the same role. It was always the parallel of the
# Pad's restoreClear, each over its own document model; the offer around both
# is the one copy, and the cure for this one would be a document model the two
# editors share.
# 54 -> 55, counted honestly: paintPenSwoosh. Every pen colour change on each
# editor comes through it, and Recolor's bar shows the pen's colour, so both
# now call lib/recolor.js's sync() from there. Flip's was already a function
# over lib/penswoosh.js; the Pad's was that lib's wiring held in a const,
# which the census does not read, and is a function now for the same two
# lines. An adapter on each side over two shared libs, like _eraserSize and
# _brushWidth; the cure would be one pen-colour event both editors raise.
# 55 -> 49, the right way: step 2 of the music plan. The timeline
# (lib/musictimeline.js) and the Restart view (lib/musicrestart.js) are
# written once and paint themselves, so the strip's and the loop detail's
# adapters left both files -- drawWaveform, drawZoomWaveform, formatTimeH,
# getZoomWindow, requestZoomWaveformDraw, updateZoomHandles -- and none came in.
# 49 -> 57, counted honestly: the words on the back of the paper (the Bloob
# in Flip, Dec 27). The typing, the glide, the tools and Play are ONE
# (lib/bloobside.js, lib/bloob.js). What is twice is the twenty lines that
# KEEP the words: bloobOf, bloobKept, bloobTyped, bloobLaid, bloobAlone,
# bloobSmall, bloobRests, bloobSide. They are in each editor's own file because
# a file of their own may not come (the first open after an update, a weak
# signal), and words a save does not say are words lost. Three ask an editor's
# own questions (its save, its drawing, its take); five are the same line
# twice. The cure is one keeper in the page itself, there whenever the page is,
# and it is the first piece of posting them (FUTURE.md 6az, step 3), which
# adds to the same eight.
# 57 -> 49, by that cure (the same evening): _skribl_bloob_keep.html, one keeper
# in both editors' pages. Each editor hands it its own four or five answers and
# has a plain one for a page from just before there was a keeper (below).
PARALLEL_RATCHET = 49
check(f"the Pad (app.js and its editor modules) and flip.js define at most "
      f"{PARALLEL_RATCHET} of the same function names", len(shared) <= PARALLEL_RATCHET,
      f"{len(shared)}: {', '.join(shared[:8])}... — each one is a fix that has "
      "to be made twice, with nothing to catch the second")

print("\nSURFACES — fixes that were made on one side and must stay on both")
# Each of these was an actual production fault. They are asserted by shape
# rather than by string where possible, because the point is the behaviour.
posted = (STATIC / "lib" / "posted.js").read_text(encoding="utf-8")
check("the post body helper is shared, not implemented twice",
      "function skriblPackBody" in posted
      and "skriblPackBody" in (STATIC / "editor_post.js").read_text(encoding="utf-8")
      and "skriblPackBody" in flip_src,
      "lib/posted.js loads before both; a second copy is a second thing to drift")

editor_html = (TPL / "skribl_editor.html").read_text(encoding="utf-8")
flip_html = (TPL / "skribl_flip.html").read_text(encoding="utf-8")
check("both editors are told where the player opens",
      "SKRIBL_PLAYER_TARGET" in editor_html and "SKRIBL_PLAYER_TARGET" in flip_html,
      "Pad navigated in place and Flip opened a tab, for no reason beyond one "
      "being a <button> and the other an <a>")

keep_html = (TPL / "_skribl_bloob_keep.html").read_text(encoding="utf-8")
loose = {"skribl_editor.html": editor_html, "skribl_flip.html": flip_html}
nested = {k: re.findall(r"\{%-?\s*(?:(end)?(if|for|with))\b[^%]*%\}|(\{%\s*include 'skribl/_skribl_bloob_keep.html'\s*%\})", v) for k, v in loose.items()}


def deep(marks):
    """How many conditions the keeper is under on that page (None: it is not there)."""
    at = 0
    for end, word, keeper in marks:
        if keeper:
            return at
        if word == "if":
            at += -1 if end else 1
    return None


mine = {f.name: re.findall(r"\bfunction\s+(bloob(?!On\b)\w*)|\blet\s+(_bloob\w*)", f.read_text(encoding="utf-8"))
        for f in [STATIC / "flip.js"] + sorted(STATIC.glob("editor_*.js"))}
check("a drawing's words have one keeper, in the page itself on every page of both editors, whatever it is opened for; neither has another of its own",
      all(deep(m) == 0 for m in nested.values()) and "window.SkriblBloobKeep = function (ed)" in keep_html and not any(mine.values())
      and all((STATIC / f).read_text(encoding="utf-8").count("window.SkriblBloobKeep && window.SkriblBloobKeep(ed)") == 1 for f in ("flip.js", "editor_draft.js")),
      f"{ {k: deep(m) for k, m in nested.items()} }, { {k: v for k, v in mine.items() if v} }")

check("neither surface hardcodes a link target",
      'target="_blank"' not in flip_html and 'target="_blank"' not in editor_html,
      "a literal here is right by luck and wrong to keep")

print("\nSURFACES — the chrome's colours live in one place")
# v230 phase 1 of light mode: 179 neutral literals moved out of the call sites
# and into :root, with their values unaltered — all nine rendered scenes came
# back pixel-identical. The point of the move is that a light palette is then a
# second block rather than an archaeology exercise, and the point of THIS
# assertion is that the move does not quietly erode: one hard-coded grey added
# next month is one control that stays dark when the theme flips, and nothing
# else would catch it.
#
# `#fff`, `#0d0f14` and `#f6f2ea` are excluded deliberately. White is almost
# always text on a coloured fill, which stays white either way; #0d0f14 and
# #f6f2ea are the CANVAS defaults, dark and Paper, the document's own colours:
# the theme picks which one a new drawing starts on (lib/canvasground.js) and
# never repaints either, so neither belongs in a ramp that flips.
def neutral_literals(name):
    css = (STATIC / name).read_text(encoding="utf-8")
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)      # prose quotes colours
    # where they are DEFINED — the bare :root ramp AND any themed override of
    # it (:root[data-theme="light"]), which is by definition a second block of
    # literals for the same tokens.
    css = re.sub(r":root(?:\[[^\]]*\])?\s*\{.*?\n\}", "", css, flags=re.S)
    out = []
    # The rgb()/rgba() FUNCTION form is a hard-coded neutral too, and the first
    # version of this only looked for #hex — so `background: rgb(23, 27, 35)`
    # sat on two controls and stayed dark in light mode with nothing to say so.
    # Pure black and pure white are skipped: they are the alpha washes, which
    # --wash-rgb already flips.
    for m in re.finditer(r"rgba?\(\s*(\d{1,3})\s*,\s*(\d{1,3})\s*,\s*(\d{1,3})\s*[,)]", css):
        r, g, b = (int(m.group(i)) for i in (1, 2, 3))
        if max(r, g, b) - min(r, g, b) > 30:
            continue
        if (r, g, b) in ((0, 0, 0), (255, 255, 255)):
            continue
        out.append(f"rgb({r},{g},{b})")
    for m in re.finditer(r"#[0-9a-fA-F]{3,6}\b", css):
        h = m.group(0).lower()
        if h in ("#fff", "#ffffff", "#0d0f14", "#f6f2ea"):
            continue
        v = h.lstrip("#")
        if len(v) == 3:
            v = "".join(c * 2 for c in v)
        r, g, b = int(v[0:2], 16), int(v[2:4], 16), int(v[4:6], 16)
        if max(r, g, b) - min(r, g, b) <= 30:            # neutral enough to need flipping
            # var(--token, #fallback): the token always resolves, so the literal
            # after it is unreachable in practice.
            before = css[max(0, m.start() - 80):m.start()]
            if re.search(r"var\(\s*--[a-z0-9-]+\s*,\s*$", before):
                continue
            out.append(h)
    return out

stray = {n: neutral_literals(n) for n in ("styles.css", "flip.css")}
total = sum(len(v) for v in stray.values())
check("no hard-coded neutral outside :root in either sheet",
      total == 0,
      "; ".join(f"{n}: {', '.join(sorted(set(v)))}" for n, v in stray.items() if v)
      + " — every grey the chrome paints has to be a token, or it will not "
        "follow a light theme")

print("\nSURFACES — no new colour written straight into a rule")
# THE OWNER'S "All yes", Nov 22, 8:31 AM, to the colour audit's choice 10, its
# second half (docs/COLOR-AUDIT.md): a colour written into a rule, not named
# by a token, is how a copy drifts from its original (choice 6 found three).
# Every sheet's count is held where it stood that morning, read the audit's
# own way (harness/tools/coloraudit.py, inventory(): a colour in a
# declaration that is not a custom property, comments set aside), and never
# chased down: a sheet whose count falls says so here, and its ceiling may
# come down with it. A sheet that is not in the list starts at none. A token
# (a custom property) may still be defined with a colour: that is where a
# colour belongs. player.css is left out: cssgraph makes it from styles.css,
# so its colours are styles.css's.
sys.path.insert(0, str(ROOT / "harness" / "tools"))
import coloraudit  # noqa: E402

COLOUR_CEILING = {
    "skribl/static/styles.css": 216, "social/static/social.css": 13,
    "skribl/static/face.css": 1, "skribl/static/flip.css": 31, "skribl/static/fullband.css": 26,
    "skribl/static/fullbar.css": 63, "skribl/static/gallerysection.css": 93, "skribl/static/inlineplayer.css": 56,
    "skribl/static/letters.css": 5, "skribl/static/pagemenu.css": 1, "skribl/static/posted.css": 10,
    "skribl/static/postfull.css": 2, "skribl/static/segslider.css": 1,
}
over, under = [], []
for sheet in sorted([*(ROOT / "skribl" / "static").glob("*.css"), *(ROOT / "social" / "static").glob("*.css")]):
    rel = sheet.relative_to(ROOT).as_posix()
    if rel == "skribl/static/player.css":
        continue
    n, most = coloraudit.inventory(rel)["literals"], COLOUR_CEILING.get(rel, 0)
    if n > most:
        over.append(f"{rel}: {n}, its ceiling {most}")
    elif n < most:
        under.append(f"{rel}: {n} (its ceiling {most} may come down)")
check("no sheet writes more colours straight into its rules than its ceiling, set on Nov 22 and only lowered since (the"
      " editors' styles.css 216, the site's social.css 13, each other sheet its own; a new sheet none): a new colour is a"
      " named token",
      not over, "; ".join(over) + " -- name it as a token (a custom property) and use the token")
for line in under:
    print(f"    fewer than its ceiling: {line}")

print("\nSURFACES — no stylesheet hides in a JavaScript string")
# FOUR runtime <style> elements were found here, in two duplicated pairs:
# editor_photo.js/flip.js built the slider-nudger sheet, editor_music.js/flip.js
# built the zoom-bar sheet. Being strings put them outside every colour audit —
# a ratchet reads .css files — which is why the +/- buttons beside every slider
# stayed dark after the whole rest of the chrome had flipped to light. And the
# copies had already drifted: only Pad's zoom bar carried its 640px rule.
#
# `element.style` is NOT what this bans. Positioning one node is a different
# thing from shipping a stylesheet; the eraser cursor sets its own cssText and
# is painted ON the canvas, which follows no theme.
injectors = []
for js in sorted((STATIC).glob("*.js")) + sorted((STATIC / "lib").glob("*.js")):
    body = js.read_text(encoding="utf-8")
    if re.search(r"createElement\(\s*['\"]style['\"]\s*\)", body):
        injectors.append(js.name)
check("no editor script builds a stylesheet at runtime",
      not injectors,
      ", ".join(injectors) or "CSS in a string is CSS no audit can read, and "
      "two copies of it drift with nothing to show the diff")

print("\nSURFACES — every module a page loads is a module that page can reach")
# THREE DEAD LOADS FOUND BY HAND IN ONE SWEEP, which is a pattern and not three
# incidents:
#
#   * the in-post macro and the library page both loaded lib/sharecard.js;
#     inlineplayer.js never reads window.SkriblShareCard, and the only real
#     reader was verify_inline.py evaluating band() IN the page.
#   * the player loaded lib/photofit.js, whose only consumer is lib/artwork.js
#     — an editor module that is not on that page. It cost 1,155 B of a ratchet
#     with SIX BYTES of headroom, and that headroom was the standing argument
#     against putting anything new on the player.
#
# A surface inherits an asset list from the surface it was copied from, and
# nothing notices when the requirement does not come with it. This is that
# check: for every lib/*.js a template loads, SOMETHING that template also
# loads must read one of the globals it exports.
#
# EXPORTS ARE PLURAL. lib/media_validation.js assigns eight globals and the
# ones actually read are the lowercase helpers; a check that took the first
# match would report it dead. Every `global.X =` is collected.
#
# SELF-INSTALLERS NEED NO READER, and listing them is the honest way to say so:
# lib/pillfit.js wires itself on DOMContentLoaded and exposes its API only for
# tests. An entry here is a claim that the module runs itself.
# lib/segslider.js too, since the one pill: it finds every track on the page
# itself and places its pill, so the library (and the gallery, which this
# census does not list) load it with nothing reading SkriblSegSlider -- the
# editors do read it, which is why the entry below stays needed.
# lib/homescreen.js as well: it finds its own row, card and steps sheet on
# DOMContentLoaded; SkriblHomeScreen.open exists for verify_a11y's census.
# And lib/awake.js (Jan 1): on the editors it reads each one's own Play button
# and time line by itself; SkriblAwake is what a post's player says a Play to.
_SELF_INSTALLING = {"pillfit.js", "segslider.js", "homescreen.js", "awake.js"}
# (learncard.js left this list when lib/ask.js began reading its global; ask.js
# comes once the page is up since Dec 23, and is still its reader: _later.)

_TPL = ROOT / "skribl" / "templates" / "skribl"
_ST = ROOT / "skribl" / "static"
_SURFACES = {"editor": "skribl_editor.html", "flip": "skribl_flip.html",
             "player": "skribl_player.html", "feed": "skribl_feed.html",
             "library": "skribl_library.html",
             "in-post": "_skribl_inline_player.html",
             # The Gallery section a host's page holds (after v330, the
             # owner's B): skribl_gallery_assets() is a list of its own.
             "host gallery": "_skribl_gallery_section.html"}

def _scripts(path):
    """Script SRCs only — Jinja comments are stripped first, because a note
    saying a file is NOT loaded names it too. (That false positive turned up
    the first time this was run by hand.) The SRC, not any asset in the tag:
    the in-post player's tag also names lib/recolorplay.js in a data
    attribute, a module it fetches only for a recoloured drawing, and a
    greedy match read that name in place of inlineplayer.js's and called
    every module the player reads unread."""
    body = re.sub(r"\{#.*?#\}", "", path.read_text(encoding="utf-8"), flags=re.S)
    return re.findall(r"<script[^>]*?\bsrc=\"\{\{\s*skribl_asset\('([^']+)'\)", body)

def _later(path):
    """WHAT A PAGE ASKS FOR ONCE IT IS UP (_skribl_vendor.html's list; Dec 23, when How it works' own
    scripts joined it and lib/learncard.js, which lib/ask.js reads, was called unread on both editors).
    They are loaded on that page all the same: each is one of its readers, and each lib module among them
    is held to the same question. The list's own script reads some of them too (it starts How it works'
    search), so its text is a reader."""
    body = re.sub(r"\{#.*?#\}", "", path.read_text(encoding="utf-8"), flags=re.S)
    # (And _skribl_sides.html's, since Dec 28: the words' side of the paper, which turns it as far as the pill has been pushed, is lib/sidepill.js's reader.)
    vend = "".join(re.sub(r"\{#.*?#\}", "", (_TPL / n).read_text(encoding="utf-8"), flags=re.S) for n in ("_skribl_vendor.html", "_skribl_sides.html") if n in body)
    return re.findall(r"skribl_asset\('([^']+)'\)\s*\|\s*tojson", vend) + re.findall(r"side_script='([^']+)'", body), vend


def _unread(asset, siblings):
    """True when nothing else the page loads names any global this module
    exports. EXPORTS ARE PLURAL — every `global.X =` counts."""
    body = (_ST / asset).read_text(encoding="utf-8")
    # `= ` and not `==`/`===`: a module that only COMPARES a global it reads
    # (lib/helplearn.js asks `typeof window.shelfSetTool === 'function'`)
    # exports nothing by doing so.
    names = set(re.findall(r"(?:global|window)\.([A-Za-z_][A-Za-z0-9_]*)\s*=(?!=)", body))
    if not names:
        return False          # exports nothing; it is a side-effect module
    return not any(n in src for a, src in siblings.items()
                   if a != asset for n in names)

_orphans, _exempted = [], {}
for _surf, _tpl in sorted(_SURFACES.items()):
    _p = _TPL / _tpl
    if not _p.is_file():
        continue
    _more, _vend = _later(_p)
    _assets = _scripts(_p) + [a for a in _more if a not in _scripts(_p)]
    _src = {a: (_ST / a).read_text(encoding="utf-8")
            for a in _assets if (_ST / a).is_file()}
    if _vend:
        _src["_skribl_vendor.html"] = _vend
    for _a in _assets:
        if not _a.startswith("lib/") or not (_ST / _a).is_file():
            continue
        if (_ST / _a).name in _SELF_INSTALLING:
            _exempted.setdefault((_ST / _a).name, []).append(_surf)
            continue
        if _unread(_a, _src):
            _orphans.append(f"{_surf}:{_a}")
check("no page loads a lib module nothing on that page reads",
      not _orphans, ", ".join(_orphans) +
      " — an asset list copied from another surface without the requirement "
      "that justified it; either something must read it or it must go")

# AN EXEMPTION NOTHING CHECKS IS WHERE THE NEXT DEAD LOAD HIDES. Each entry in
# _SELF_INSTALLING makes three claims, and all three go stale on their own:
# that some surface still loads it, that it still wires itself (so it needs no
# reader), and that it still NEEDS the exemption — once something on the page
# reads it, the entry stops being a statement and becomes cover.
_stale = []
for _name in sorted(_SELF_INSTALLING):
    _hits = _exempted.get(_name)
    if not _hits:
        _stale.append(f"{_name}: no surface loads it — drop the entry")
        continue
    _body = (_ST / "lib" / _name).read_text(encoding="utf-8")
    # (As the page is ready; or, for a file that comes once it is up, by watching something on it: lib/awake.js.)
    if not re.search(r"DOMContentLoaded|new (?:global\.)?MutationObserver\(", _body):
        _stale.append(f"{_name}: no longer wires itself, so it now needs a reader")
    _needed = False
    for _surf in _hits:
        _sib = {a: (_ST / a).read_text(encoding="utf-8")
                for a in _scripts(_TPL / _SURFACES[_surf]) if (_ST / a).is_file()}
        if _unread(f"lib/{_name}", _sib):
            _needed = True
    if not _needed:
        _stale.append(f"{_name}: something reads it on every surface — "
                      "the exemption is doing nothing and hiding the next one")
check("every self-installing exemption still earns its place",
      not _stale, "; ".join(_stale) or
      f"{len(_SELF_INSTALLING)} exemption(s), each loaded, self-wiring, and "
      "load-bearing — an entry here is a claim that the module runs itself")

# A HOST'S GALLERY SECTION LOADS WHAT /GALLERY'S DOES, AND ONLY THAT (after
# v330, the owner's B). /gallery keeps its own script tags, because its page's
# own modules sit among the section's and gallery.js must run last there (the
# boot flag); a host's page loads the section through skribl_gallery_assets().
# Two lists of one thing drift, so they are held together: the macro's scripts
# are /gallery's, in /gallery's order, without the page's own (the ••• menu,
# the theme switch, what is open, Report a problem, the marks). The player's
# nine are neither's: every page that shows a post loads them, with
# skribl_inline_assets().
_PAGE_ONLY = {"lib/pagemenu.js", "lib/theme.js", "lib/opensurfaces.js", "lib/report.js", "lib/marks.js"}
_gal_section = [a for a in _scripts(_TPL / "skribl_gallery.html") if a not in _PAGE_ONLY]
_host_section = _scripts(_TPL / "_skribl_gallery_section.html")
check("a host's Gallery section loads /gallery's section scripts, in /gallery's order, and nothing else",
      bool(_host_section) and _host_section == _gal_section,
      f"/gallery's, without its page's own: {_gal_section}; the host's macro: {_host_section}")

# THE SHARED-MODULE INDEX CENSUS LIVED HERE AND IS GONE, which is the point.
# It checked that START-HERE.md's table agreed with the templates, and it found
# three wrong rows and three missing ones in v281. harness/gen_docs.py now
# GENERATES that table from the templates and each module's own opening
# sentence, so there is no second copy to disagree — and a gate that guards a
# fact nothing restates is pure cost. Derive, then delete, then gate.

print("\nSURFACES — stylesheets keep no rule nothing can match")
# 31 class names had rule-sets in styles.css, flip.css and player.css and were
# applied by NOTHING — no template, no script, no test, no example host. About
# 7.8 KB, and every byte of it served: a whole "More tools" drawer, a help
# button cluster, a fine-tune stepper, a size picker, a magnifier toggle, a tab
# slider, a loading spinner and its @keyframes. Dead CSS is quieter than dead
# JavaScript because nothing ever fails to load — the rule simply never matches.
#
# ONLY FULLY-DEAD RULE-SETS COUNT. A selector list that pairs a live class
# with a retired one keeps a dead fragment beside the live one, and trimming
# those is not worth it: the attempt ate a comment
# terminator, corrupted the shared .slider rule, and verify_sizeclass and
# verify_tray caught it. A fragment that can never match costs a few bytes and
# breaks nothing; a rule-set devoted entirely to a class nobody applies is the
# thing that accumulates.
_SHEETS = sorted(_ST.rglob("*.css"))
_decomment = lambda t: re.sub(r"/\*.*?\*/", "", t, flags=re.S)

# WHAT COUNTS AS APPLYING A CLASS, and three separate things about it were
# wrong. NO CLASS NAME IS SPELLED IN THIS NOTE, deliberately: the haystack
# below is every .py in the tree, so an example written here would be the
# evidence that keeps its own subject alive. That is the third mistake, and it
# was made while fixing the first two.
#
# A SUBSTRING IS NOT A TOKEN. Membership by `in` reports a class as applied
# whenever some LONGER name ends with it -- a different class sharing a tail.
# This project's own rule about absence checks ("match the tag, the token, the
# parsed structure -- never the human sentence around it") was broken in the
# gate written to enforce it, and three rule-sets hid there. Class names are
# tokens, and `-` is not a word character, so the boundary must exclude it.
#
# AND A GENERATED FILE MUST NOT VOUCH FOR ITS OWN INPUT. cssgraph's recorded
# live-selector set is derived FROM these sheets, so including it let every
# dead selector cite its own reflection as proof it was alive. Nine more
# rule-sets hid behind that, a whole retired drawer among them. Prose stays --
# a class named in DECISIONS.md or in a suite is usually a real reference --
# but nothing generated from the stylesheets may be evidence about them.
_GENERATED = {ROOT / "harness" / "tools" / "css_live.json"}
_applied_tokens = set()
for _p in ROOT.rglob("*"):
    if not _p.is_file() or ".git" in _p.parts or "__pycache__" in _p.parts:
        continue
    if _p in _GENERATED:
        continue
    if _p.suffix in (".html", ".js", ".py", ".md", ".txt", ".json", ".yml", ".yaml", ".sh"):
        _applied_tokens |= set(re.findall(r"[A-Za-z][\w-]*",
                                          _p.read_text(encoding="utf-8", errors="ignore")))

def _rulesets(css):
    """(selector, depth) for every rule-set, at any nesting depth."""
    i, n, depth, start, stack, out = 0, len(css), 0, 0, [], []
    while i < n:
        if css.startswith("/*", i):
            j = css.find("*/", i + 2); i = (j + 2) if j != -1 else n; continue
        if css[i] == "{":
            stack.append(css[start:i]); depth += 1; i += 1; start = i; continue
        if css[i] == "}":
            if stack: out.append(stack.pop())
            depth -= 1; i += 1; start = i; continue
        i += 1
    return out

_dead_rules = []
for _sheet in _SHEETS:
    for _sel in _rulesets(_sheet.read_text(encoding="utf-8")):
        _clean = _decomment(_sel).strip()
        if not _clean or _clean.startswith("@"):
            continue
        _parts = [q.strip() for q in _clean.split(",") if q.strip()]
        if not _parts:
            continue
        if all(any(c not in _applied_tokens
                   for c in re.findall(r"\.([a-z][a-z0-9-]{2,})", q)) and
               re.findall(r"\.([a-z][a-z0-9-]{2,})", q)
               for q in _parts):
            _dead_rules.append(f"{_sheet.name}: {_clean.splitlines()[0][:52]}")

check("no stylesheet keeps a rule-set whose every selector is unmatched",
      not _dead_rules,
      "; ".join(_dead_rules[:5]) +
      (f" (+{len(_dead_rules) - 5} more)" if len(_dead_rules) > 5 else "") +
      " — a class nothing applies, styled anyway, and served to everyone"
      if _dead_rules else
      f"{len(_SHEETS)} stylesheets, every rule-set reachable by some class the "
      "tree actually applies")


print("\nSURFACES — what the player is made to download")
# Not a pass/fail on size: this is the number the JS-only byte ratchet in
# verify_player_isolation.py cannot see, reported so it stops being invisible.
player_html = (TPL / "skribl_player.html").read_text(encoding="utf-8")
sheets = re.findall(r"skribl_asset\('([^']+\.css)'\)", player_html)
css_bytes = sum((STATIC / s).stat().st_size for s in sheets if (STATIC / s).is_file())
check("the player's stylesheets are accounted for somewhere",
      bool(sheets),
      "no stylesheet found to measure")
print(f"    player loads {', '.join(sheets)} = {css_bytes:,} B raw for a "
      f"{len(player_html):,} B template")
print("    the byte ratchet in verify_player_isolation.py counts JavaScript "
      "only, so this walks past it")

print("\nSURFACES — the site says a shared word from one place, and has one report sheet")
# ONE BOOK OF WORDS AND ONE REPORT SHEET (the Bluesky diagnostic's plumbing; the owner's "yes, quietly", Nov 28):
# "That didn't reach us…" was written out 17 times in 14 files, the report sheet four times. A copy is how they drift.
SOCIAL = ROOT / "social"
_book = {}
exec(compile((SOCIAL / "words.py").read_text(encoding="utf-8"), "words.py", "exec"), _book)
BOOK = _book["SITE_WORDS"]
_site_files = sorted([*(SOCIAL / "templates" / "social").glob("*.html"), *(SOCIAL / "static").glob("*.js")])
_COMMENT = re.compile(r"\{#.*?#\}", re.S)
copies = {}
for f in _site_files:
    text = f.read_text(encoding="utf-8")
    if f.suffix == ".html":
        text = _COMMENT.sub("", text)          # a template's own notes may quote what it says
    for key, words in BOOK.items():
        if words in text:
            copies.setdefault(key, []).append(f.name)
used = {k: sum(f.read_text(encoding="utf-8").count(f"site_words.{k}") for f in _site_files) for k in BOOK}
check("every shared word is said from the book (social/words.py, site_words.<key>), never copied into a template or a"
      " script, and each is said somewhere",
      not copies and all(used.values()) and len(BOOK) >= 5,
      f"copies {copies}; used {used}")
_reasons = {f.name: len(re.findall(r'class="post-reasons"', _COMMENT.sub("", f.read_text(encoding="utf-8"))))
            for f in (SOCIAL / "templates" / "social").glob("*.html")}
_calls = sum(len(re.findall(r"\breport_sheet\(", f.read_text(encoding="utf-8")))
             for f in (SOCIAL / "templates" / "social").glob("*.html") if f.name != "_report.html")
check("one report sheet: its reasons are drawn in _report.html alone, and the four kinds (a post, a comment, a person,"
      " a letter) each call it",
      {k: v for k, v in _reasons.items() if v} == {"_report.html": 1} and _calls == 4,
      f"reasons drawn in {({k: v for k, v in _reasons.items() if v})}; calls {_calls}")

bad = [r for r in results if not r[0]]
print(f"\n{'=' * 62}\n{len(results) - len(bad)}/{len(results)} passed"
      + ("" if not bad else "  FAILURES: " + ", ".join(n for _, n in bad)))
sys.exit(1 if bad else 0)
