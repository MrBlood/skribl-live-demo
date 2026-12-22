"""Both editor scripts must reach their last line.

THE MOST EXPENSIVE BUG IN THIS CODEBASE, measured in debugging rounds, is not a
wrong pixel or a bad transform. It is `flip.js` throwing at top level and
silently abandoning every line after the throw. The page still renders, the
markup is all there, and an arbitrary SUFFIX of the behaviour is missing — so it
presents as several unrelated features breaking at once and sends you looking at
whichever one you noticed first.

Four separate rounds in a single session, every one the same shape: a function
that runs during init (`setTool()` is the usual culprit) reaches a `let` declared
further down the file, hits its temporal dead zone, and throws "Cannot access X
before initialization". `let` and `const` do not hoist the way `function` does,
and no `typeof` guard can rescue them — only declaration order can.

So each script ends with one statement whose only job is to say it got there,
and this suite reads it. That is a more reliable detector than a page-error
listener: it also catches a throw that something swallowed, and it says WHICH
file died rather than reporting a symptom three screens away.

The suite also loads each surface twice — once empty, once restoring a draft —
because restore is a second load-time code path with its own ordering, and it is
the one that runs on a returning user rather than a fresh one.

The two surfaces differ in how a draft arrives and this suite pins that rather
than flattening it: Flip restores silently, because it persists pages, media and
background and has nothing to warn about; Pad offers a banner, because its
autosave holds strokes but NOT media bytes and a silent restore would present a
partial drawing as the whole one.

CALIBRATED BY REINTRODUCING THE BUG ON PURPOSE: the suite then fails with
"Cannot access '__tdzCanary' before initialization" rather than with a missing
filmstrip — it names the file that died instead of a symptom three screens away,
which is the whole reason it exists.

THE RULE THIS YIELDS, for anyone editing either editor script: state any early
path can reach belongs WITH the early state, and anything touching state
declared further down belongs in the load handler.
"""
import json
import sys
from assertions import make_check
import browsing
import os

BASE = os.environ.get("SKRIBL_BASE", "http://127.0.0.1:5001")

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    print("SKIP: playwright is not installed")
    sys.exit(0)

results = []


check = make_check(results)


SURFACES = [
    ("Pad",  "/skribl-pad",     "pad"),
    ("Flip", "/flip", "flip"),
]

# A draft in each surface's own format, small but complete enough that the
# restore path actually runs rather than bailing on a missing field.
# Pad's own shape, from serializeAutosave() in editor_draft.js — version 1, a
# writerId, and `background` as an OBJECT rather than a string. A near-miss
# fixture restores nothing and the assertion below then blames the boot path for
# a bad test.
PAD_DRAFT = {
    "version": 1,
    "writerId": "verify-boot",
    "savedAt": "2026-01-01T00:00:00.000Z",
    "baseSnapshot": None,
    "strokes": [{"x": 10, "y": 10, "color": "#fff", "size": 6, "t": 0, "start": True},
                {"x": 90, "y": 90, "color": "#fff", "size": 6, "t": 50}],
    "strokeGroups": [2],
    "redoStrokes": None, "redoStrokeGroups": None,
    "background": {"color": "#0d0f14"},
    "photoMeta": None, "musicMeta": None,
}
FLIP_DRAFT = {
    "schemaVersion": 2, "version": 2, "playbackMode": "flip", "fps": 12,
    "canvasSize": {"cssWidth": 900, "cssHeight": 1200, "dpr": 1},
    "savedAt": "2026-01-01T00:00:00.000Z", "editIdx": 0,
    "frames": [{"strokes": [{"x": 10, "y": 10, "color": "#fff", "size": 6, "t": 0,
                             "erase": False, "start": True},
                            {"x": 90, "y": 90, "color": "#fff", "size": 6, "t": 1,
                             "erase": False}],
                "strokeGroups": [2], "background": "#0d0f14"}],
}
KEYS = {"pad": "skribl_autosave_v1", "flip": "skribl_flip_autosave_v1"}
DRAFTS = {"pad": PAD_DRAFT, "flip": FLIP_DRAFT}

with sync_playwright() as p:
    browser = p.chromium.launch()

    for label, path, key in SURFACES:
        print(f"\nBOOT [{label}] — a clean load runs the whole file")
        page = browser.new_page(viewport={"width": 1000, "height": 900})
        errs, console = [], []
        page.on("pageerror", lambda e: errs.append(str(e)))
        page.on("console", lambda m: console.append(m.text) if m.type == "error" else None)
        page.goto(BASE + path, wait_until="load")
        page.wait_for_timeout(1200)
        boot = page.evaluate("() => (window.__skriblBoot || {})")
        check(f"{label}: the script reached its last line",
              boot.get(key) is True,
              "a top-level throw abandons every line after it — the page still "
              "renders and some suffix of the behaviour is just gone")
        check(f"{label}: no uncaught error during load", not errs, "; ".join(errs[:2]))
        check(f"{label}: no console error during load", not console, "; ".join(console[:2]))
        page.close()

        print(f"BOOT [{label}] — and so does a load that restores a draft")
        page = browser.new_page(viewport={"width": 1000, "height": 900})
        errs, console = [], []
        page.on("pageerror", lambda e: errs.append(str(e)))
        page.on("console", lambda m: console.append(m.text) if m.type == "error" else None)
        page.goto(BASE + path, wait_until="load")
        page.wait_for_timeout(400)
        page.evaluate("(a) => { for (const k of Object.keys(localStorage))"
                      " if (k.indexOf('skribl') === 0) localStorage.removeItem(k);"
                      " localStorage.setItem(a[0], a[1]); }",
                      [KEYS[key], json.dumps(DRAFTS[key])])
        page.reload(wait_until="load")
        page.wait_for_timeout(1400)
        boot = page.evaluate("() => (window.__skriblBoot || {})")
        check(f"{label}: the script reached its last line with a draft to restore",
              boot.get(key) is True,
              "restore is a second load-time path with its own ordering, and it "
              "is the one a returning user takes")
        check(f"{label}: no uncaught error while restoring", not errs, "; ".join(errs[:2]))

        # ONE RESTORE MODEL (v294 audit, finding 5; owner: "Restore is your
        # recommendation"). The two surfaces used to differ here on purpose:
        # Flip restored silently and the Pad ASKED, with a "Unsaved drawing
        # found / Discard / Restore" banner, because its autosave once held
        # strokes but not media bytes. The bytes come back from IndexedDB now
        # (v222), so the reason for asking is gone and a returning user sees
        # their work at once on both editors. Clear all in the ⋯ menu is the
        # discard, as it always was.
        if key == "pad":
            check("Pad: the draft is applied at boot, as Flip's is — no banner asks first",
                  page.evaluate("() => { const b = document.getElementById('restoreBanner');"
                                " return (!b || b.hidden) && strokes.length > 0; }"),
                  "a banner, or an empty canvas, on the return visit")
            page.wait_for_timeout(700)
        # NOT `typeof frames !== 'undefined'`. `window.frames` is the iframe
        # list and exists in every browser, so that test is always true — on
        # Flip a real top-level `let frames` shadows it and the expression
        # worked by luck, while on Pad it resolved to window.frames[0] and threw.
        expr = ("() => { try { return frames[0].strokes.length; }"
                " catch (e) { return -1; } }") if key == "flip" else (
               "() => { try { return strokes.length; } catch (e) { return -1; } }")
        strokes = page.evaluate(expr)
        check(f"{label}: the draft restores when taken",
              strokes == 2,
              f"{strokes} strokes — 0 means the draft was ignored, -1 means the "
              f"file died before the state even existed")
        check(f"{label}: still no uncaught error after restoring",
              not errs, "; ".join(errs[:2]))
        page.close()

    # THE READINESS HELPER ITSELF, MUTATION-TESTED. browsing.goto() is what
    # every suite now uses to reach a surface, so a version of it that cannot
    # notice a dead page weakens all 45 of them at once — which is exactly what
    # shipped in v282: it swallowed the timeout with `except: pass`. An outside
    # audit found it, in the same release that added "a green check is not
    # evidence until it has been shown to go red" to WORKING-AGREEMENTS.md.
    #
    # So the fix is not asserted by reading the code; the helper is RUN against
    # pages that cannot boot. Against the pre-fix module these three cases all
    # report success, which is the defect stated as a measurement.
    print("\nBOOT [helper] — browsing.goto() can actually go red")

    def _outcome(fn):
        try:
            fn()
        except browsing.BootFailure:
            return "BootFailure"
        except Exception as e:
            return type(e).__name__
        return "succeeded"

    def _nav(path, **kw):
        # `block` and `init` are this helper's own; everything else is goto's.
        block_js = kw.pop("block", None)
        init_js = kw.pop("init", None)

        def run():
            pg = browser.new_page(viewport={"width": 1000, "height": 900})
            if block_js:
                pg.route(block_js, lambda r: r.abort())
            if init_js:
                pg.add_init_script(init_js)
            try:
                browsing.goto(pg, BASE, path, **kw)
            finally:
                pg.close()
        return run

    for label, path, key in SURFACES:
        script = "**/app.js*" if key == "pad" else "**/flip.js*"
        check(f"helper: {label} booting normally is allowed through",
              _outcome(_nav(path)) == "succeeded",
              "a readiness check that rejects a healthy page is worse than none")
        check(f"helper: {label} with its script aborted RAISES",
              _outcome(_nav(path, block=script, boot_timeout=2500)) == "BootFailure",
              "the pre-fix helper returned success here — a dead page, reported "
              "as ready, failing three screens later as 'no editor'")

    check("helper: a surface whose marker never lands RAISES",
          _outcome(_nav("/flip", boot_timeout=2500,
                        init="Object.defineProperty(window,'__skriblBoot',"
                             "{get:()=>undefined,set:()=>{}});")) == "BootFailure",
          "the real defect shape: the script loads and throws before its last "
          "line, so the marker is never set")

    check("helper: require_boot=False lets a deliberately unbooted page through",
          _outcome(_nav("/skribl-pad", block="**/app.js*", require_boot=False)) == "succeeded",
          "verify_visual aborts app.js ON PURPOSE to assert the editor is not "
          "blank while it downloads — that page can never set the marker")

    check("helper: a path with no known marker is not required to have one",
          _outcome(_nav("/no-such-surface")) == "succeeded",
          "verify_example points BASE at the example HOST app, whose root is "
          "not a Skribl surface at all")

    check("helper: require_boot=True with no known marker RAISES",
          _outcome(_nav("/no-such-surface", require_boot=True)) == "BootFailure",
          "that combination is a programming error, not a slow page")

    browser.close()

bad = [r for r in results if not r[0]]
print(f"\n{'=' * 62}\n{len(results) - len(bad)}/{len(results)} passed"
      + ("" if not bad else "  FAILURES: " + ", ".join(n for _, n in bad)))
sys.exit(1 if bad else 0)
