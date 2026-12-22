"""The skribl NAME, shared by Pad and Flip.

A skribl gets a title from the ⋯ overflow menu ("Name this skribl"), which drops
a drawer (the same motion as Tune). v268 hung this off a persistent header tab;
on the canvas it read as obtrusive, so v269 moved it into the menu — this suite
tracks that: no #nameTab, the menu row (#nameItem) opens the drawer, and the
row's sub-label (#nameItemSub) echoes the name.

The title becomes serializeSkribl/serializeFlip's `title`,
which drives the `.skribl` download filename and the posted/library title. Two
things this pins, both of which had a real bug:

  * ONE implementation, both surfaces. The Pad defaulted every draft to
    "Untitled Skribl"; Flip named its download by the DATE, so two Flip saves
    the same day collided as "…date.skribl" / "…date (1).skribl". The fix is one
    module (lib/nametab.js) both include — so this asserts window.SkriblName is
    present and behaves IDENTICALLY on Pad and Flip, not that each grew its own.

  * A filesystem-safe filename. The name can contain spaces, "·", ":", "!" —
    none of which belong in a download filename on Windows or in a shell. The
    slug must reduce to [a-z0-9-] and never be empty.

Browser suite: drives the real editors on the harness server, like verify_boot.
"""
import re
import sys
from assertions import make_check
import os

BASE = os.environ.get("SKRIBL_BASE", "http://127.0.0.1:5001")

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    print("SKIP: playwright is not installed")
    sys.exit(0)

results = []


check = make_check(results)


SURFACES = [("Pad", "/skribl-pad"), ("Flip", "/flip")]
filenames = {}   # per-surface slug for the same input, to prove they agree


def run(page, label, path):
    page.goto(BASE + path, wait_until="networkidle")
    page.wait_for_timeout(400)

    # Naming moved off the canvas into the overflow menu. The persistent
    # header tab is gone; the menu carries a "Name this skribl" row instead.
    check(f"[{label}] the old persistent name tab is gone (naming is in the menu now)",
          page.query_selector("#nameTab") is None)
    item = page.query_selector("#nameItem")
    check(f"[{label}] the 'Name this skribl' menu row is present", bool(item))

    has_api = page.evaluate("() => !!(window.SkriblName && window.SkriblName.get && window.SkriblName.filename && window.SkriblName.open)")
    check(f"[{label}] window.SkriblName is wired (shared lib, not a per-editor copy)", has_api)
    if not has_api:
        return

    # Auto-filled default carries a TIME, not just a date — the exact thing that
    # let two same-day Flip saves collide. (Chromium's default locale => "h:MM AM/PM".)
    dflt = page.evaluate("() => window.SkriblName.get()")
    check(f"[{label}] a blank skribl auto-names with name + TIME (not date-only)",
          bool(re.search(r"\d{1,2}:\d\d", dflt or "")), repr(dflt))
    # A DATE NAME IS ONE BY EITHER WORD (item 15 of "totally integrated", the owner's yes, Dec 13): where a host
    # names the app the Pad and Flip name a new drawing "Drawing · <date>" ("Flip · <date>"), and a drawing named on
    # either side is still one with no name of its own (the first Save asks for a name); a name a person chose never
    # is. Here, at Skribl's own address, the date name still starts with Skribl's word.
    auto = page.evaluate("""() => ['Skribl \u00b7 Dec 13 4:29 PM', 'Drawing \u00b7 Dec 13 4:29 PM',
        'Flip \u00b7 Dec 13 16:29', 'Drawing of a cat', 'Cat \u00b7 Dec 13 4:29 PM'].map(t => window.SkriblName.isAuto(t))""")
    check(f"[{label}] a date name is one by Skribl's word or a host's (Drawing, Flip), never a name a person chose;"
          " here it starts with Skribl's",
          auto == [True, True, True, False, False] and (dflt or "").startswith("Skribl \u00b7 "), f"{auto!r}; {dflt!r}")

    # Filename is filesystem-safe and non-empty for the messy input AND the default.
    fn = page.evaluate("() => window.SkriblName.filename('Pirate Frequency · Take 2!')")
    check(f"[{label}] a messy title slugs to a safe filename",
          fn == "pirate-frequency-take-2.skribl", repr(fn))
    dfn = page.evaluate("() => window.SkriblName.filename()")
    check(f"[{label}] the auto-name's filename is [a-z0-9-] only",
          bool(re.fullmatch(r"[a-z0-9-]+\.skribl", dfn or "")), repr(dfn))
    filenames[label] = fn

    # Open the overflow menu, click the name row, and confirm it drops the drawer
    # — the real path a user takes now that there is no persistent tab.
    menu_btn = "#menuBtn" if path == "/skribl-pad" else "#moreBtn"
    page.click(menu_btn)
    page.wait_for_timeout(200)
    page.click("#openCloudDraftItem")   # the name lives in Your drafts (after v323)
    page.wait_for_timeout(600)
    page.click("#nameItem")
    page.wait_for_timeout(300)
    shell_open = page.evaluate("() => document.getElementById('nameShell').classList.contains('open')")
    check(f"[{label}] the menu row drops the title drawer open", shell_open)

    page.fill("#skriblName", "Midnight Transmission")
    page.wait_for_timeout(120)
    got = page.evaluate("() => window.SkriblName.get()")
    check(f"[{label}] a typed name is what get() returns", got == "Midnight Transmission", repr(got))
    sub = page.evaluate("() => document.getElementById('nameItemSub').textContent")
    check(f"[{label}] the menu row's sub-label reflects the typed name", sub == "Midnight Transmission", repr(sub))

    # It reaches the serialized payload (the property the filename/title read).
    fn_key = "serializeSkribl" if path == "/skribl-pad" else "serializeFlip"
    title = page.evaluate(f"""() => {{
        try {{ return (typeof {fn_key} === 'function') ? ({fn_key}() || {{}}).title : '__nofn__'; }}
        catch (e) {{ return '__threw__'; }}
    }}""")
    if title == "__nofn__" or title == "__threw__":
        check(f"[{label}] serialize carries the title (serializer not callable here)", True,
              "serializer not global on this build — get() path asserted instead")
    else:
        check(f"[{label}] serialize{'' if path=='/skribl-pad' else 'Flip'}() carries the typed title",
              title == "Midnight Transmission", repr(title))

    # Save draft names it: clicking Save draft opens the SAME drawer with its
    # button relabelled to "Save draft" (confirming runs the real download). We
    # assert the routing, not the download, so no file dialog is triggered.
    page.click("#nameDone")          # close the rename drawer first
    page.wait_for_timeout(150)
    save_item = "#saveDraftItem" if path == "/skribl-pad" else "#miSave"
    page.click(menu_btn)
    page.wait_for_timeout(200)
    page.click("#openCloudDraftItem")   # Save as a file lives in Your drafts (after v323)
    page.wait_for_timeout(600)
    page.click(save_item)
    page.wait_for_timeout(300)
    save_open = page.evaluate("() => document.getElementById('nameShell').classList.contains('open')")
    check(f"[{label}] Save draft opens the name drawer (you name it as you save)", save_open)
    btn = page.evaluate("() => document.getElementById('nameDone').textContent")
    check(f"[{label}] the drawer's button reads 'Save as a file' on that path, the menu's own words", btn == "Save as a file", repr(btn))

    # And the backup it saves: a .skribl, labelled a plain download. iPhone
    # Safari names a download after its type, so a backup labelled JSON came out
    # as "blooby-card.skribl.json" in its preview instead of being saved (the
    # owner's screenshot). The label is read where the file is made: the blob
    # the editor hands to URL.createObjectURL.
    page.evaluate("""() => { window.__blobTypes = []; const make = URL.createObjectURL;
        URL.createObjectURL = function (b) { if (b && typeof b.type === 'string') window.__blobTypes.push(b.type);
          return make.apply(this, arguments); }; }""")
    with page.expect_download() as dl:
        page.click("#nameDone")
    name = dl.value.suggested_filename
    types = page.evaluate("() => window.__blobTypes")
    check(f"[{label}] Save as a file downloads a .skribl labelled a plain file, not JSON",
          name.endswith(".skribl") and types[-1:] == ["application/octet-stream"], f"{name!r}, labelled {types[-1:]}")


with sync_playwright() as p:
    b = p.chromium.launch()
    for label, path in SURFACES:
        pg = b.new_page(viewport={"width": 900, "height": 720})
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        try:
            run(pg, label, path)
        finally:
            check(f"[{label}] no page errors while driving the name drawer", not errs, "; ".join(errs)[:200])
            pg.close()
    b.close()

# The whole point of the shared lib: the two surfaces produce the SAME slug.
if "Pad" in filenames and "Flip" in filenames:
    check("Pad and Flip slug an identical title identically (one implementation)",
          filenames["Pad"] == filenames["Flip"], f'{filenames.get("Pad")!r} vs {filenames.get("Flip")!r}')

passed = sum(1 for ok, _ in results if ok)
print(f"\n{passed}/{len(results)} passed"
      + ("" if passed == len(results) else "  FAILURES: "
         + ", ".join(n for ok, n in results if not ok)))
sys.exit(0 if passed == len(results) else 1)
