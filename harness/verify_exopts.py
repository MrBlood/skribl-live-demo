"""Export options: output size + page range (Flip).

GIF export had a hardcoded 480px cap with no way out, and every export always
covered every page. Both are now controlled from the export sheet, and — this is
the part worth guarding — **one pair of helpers (exDims / exRange) feeds all three
encoders**, so GIF, WebM and MP4 cannot disagree about what "Small" or "pages 2-4"
means. The old 480 cap is gone: 'full' is the default, so a GIF is now native
resolution unless the user asks smaller.

These assertions are byte-level on purpose. A size control that only changes a
label, or a range that quietly exports everything, would pass any UI-state check;
the only honest test is to export and read the dimensions and frame count out of
the file. That is possible here because gifenc is vendored (v104) — before that,
none of this could have been verified in-sandbox at all.

Still session-only state: nothing here reaches the payload.
"""
from playwright.sync_api import sync_playwright
from assertions import make_check
import browsing
import os

BASE = os.environ.get("SKRIBL_BASE", "http://127.0.0.1:5001")

results = []
check = make_check(results)


def parse_gif(b):
    """Screen size + frame count, straight out of the GIF byte stream."""
    if b[:6] not in (b"GIF89a", b"GIF87a"):
        raise ValueError("not a GIF")
    w = b[6] | (b[7] << 8)
    h = b[8] | (b[9] << 8)
    flags = b[10]
    pos = 13
    if flags & 0x80:
        pos += 3 * 2 ** ((flags & 7) + 1)
    frames = 0
    while pos < len(b):
        blk = b[pos]
        if blk == 0x21:
            pos += 2
            size = b[pos]
            pos += 1 + size
            while b[pos]:
                pos += 1 + b[pos]
            pos += 1
        elif blk == 0x2C:
            lf = b[pos + 9]
            pos += 10
            if lf & 0x80:
                pos += 3 * 2 ** ((lf & 7) + 1)
            pos += 1
            while b[pos]:
                pos += 1 + b[pos]
            pos += 1
            frames += 1
        else:
            break
    return w, h, frames


def draw(pg, x0, n=14):
    b = pg.locator("#pad").bounding_box()
    pg.mouse.move(b["x"] + x0, b["y"] + 90)
    pg.mouse.down()
    for i in range(n):
        pg.mouse.move(b["x"] + x0 + i * 8, b["y"] + 90 + (i % 4) * 6)
    pg.mouse.up()
    pg.wait_for_timeout(100)


def export_gif(pg):
    pg.evaluate("() => openExportSheet()")
    pg.wait_for_timeout(400)
    with pg.expect_download(timeout=60000) as dl:
        pg.click("#exportGif")
    return parse_gif(open(dl.value.path(), "rb").read())


def set_opts(pg, size=None, frm=None, to=None):
    pg.evaluate("() => openExportSheet()")
    pg.wait_for_timeout(350)
    if size:
        pg.click(f'#exportSizeSeg button[data-size="{size}"]')
    if frm is not None:
        pg.fill("#exportFrom", str(frm))
        pg.dispatch_event("#exportFrom", "change")
    if to is not None:
        pg.fill("#exportTo", str(to))
        pg.dispatch_event("#exportTo", "change")
    pg.wait_for_timeout(300)


with sync_playwright() as p:
    br = p.chromium.launch()
    ctx = br.new_context(viewport={"width": 1280, "height": 950}, accept_downloads=True)
    pg = ctx.new_page()
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    browsing.goto(pg, BASE, "/flip")
    for i in range(5):
        pg.evaluate("() => addFrame()")
        draw(pg, 70 + i * 25)
    total = pg.evaluate("() => frames.length")

    print("\nDEFAULTS — full size, every page")
    check("options appear on Flip", pg.evaluate("() => !!document.getElementById('exportOptions')"))
    w, h, n = export_gif(pg)
    # Read the canvas rather than pin a pair: these were 640x460 literals and
    # broke the moment the presets were corrected to exact ratios. The contract
    # is "native by default", not any specific size.
    NAT = tuple(pg.evaluate("() => [CW, CH]"))
    check("default export is native resolution (the 480 cap is gone)",
          (w, h) == NAT, f"{w}x{h} vs native {NAT[0]}x{NAT[1]}")
    check("default export covers every page", n == total, f"{n} of {total}")

    print("\nSIZE — measured out of the file, not read off a label")
    set_opts(pg, size="small")
    w2, h2, n2 = export_gif(pg)
    check("Small downscales", max(w2, h2) == 320 and (w2, h2) != NAT, f"{w2}x{h2}")
    check("Small keeps the aspect ratio",
          abs(w2 / h2 - NAT[0] / NAT[1]) < 0.01, f"{w2}x{h2}")
    check("Small still exports every page", n2 == total, f"{n2} of {total}")
    set_opts(pg, size="medium")
    w3, h3, _ = export_gif(pg)
    check("Medium caps the long edge at 480", max(w3, h3) == 480, f"{w3}x{h3}")
    check("Medium keeps the aspect ratio",
          abs(w3 / h3 - NAT[0] / NAT[1]) < 0.01, f"{w3}x{h3}")
    set_opts(pg, size="full")
    check("Full restores native", export_gif(pg)[:2] == NAT)

    print("\nRANGE — a subset really is a subset")
    set_opts(pg, frm=2, to=4)
    w4, h4, n4 = export_gif(pg)
    check("pages 2-4 exports exactly 3 frames", n4 == 3, f"{n4} frames")
    check("and still at the chosen size", (w4, h4) == NAT, f"{w4}x{h4}")
    set_opts(pg, frm=3, to=3)
    check("a single-page range exports one frame", export_gif(pg)[2] == 1)

    print("\nCLAMPING — the inputs cannot produce a range the encoders must defend against")
    # Test the contract directly. Driving this through the two inputs one at a
    # time would trip the reversed-range swap mid-edit (from=99 while to=3 is a
    # legitimately reversed range), which is correct behaviour but a different
    # assertion than "does a too-large number clamp".
    over = pg.evaluate("() => { exFrom=99; exTo=99; return exRange(); }")
    check("an out-of-range page number clamps to the last page",
          over["from"] == total and over["to"] == total, str(over))
    set_opts(pg, frm=1, to=99)
    check("and the input is rewritten to the clamped value, not left lying",
          int(pg.input_value("#exportTo")) == total, pg.input_value("#exportTo"))
    set_opts(pg, frm=4, to=2)
    r = pg.evaluate("() => exRange()")
    check("a reversed range is swapped, not rejected", r["from"] == 2 and r["to"] == 4, str(r))
    set_opts(pg, frm=0, to=total)
    check("zero/blank clamps to page 1", pg.evaluate("() => exRange().from") == 1)
    # v143 split one combined readout ("6 of 6 · 640×460") into two, each under
    # the control it describes, and made a full range read "All 6 pages" rather
    # than "6 of 6". This assertion pinned the OLD literal and was outside the
    # regression set, so it failed silently for several releases.
    #
    # Rewritten to the CONTRACT rather than to the new wording: the note must
    # name the page count that will actually be exported. That holds for either
    # phrasing and does not need editing the next time the copy changes.
    note = pg.evaluate("() => document.getElementById('exportRangeNote').textContent")
    check("the full-range note names every page",
          str(total) in note and "page" in note.lower(), note)

    set_opts(pg, frm=2, to=3)
    note = pg.evaluate("() => document.getElementById('exportRangeNote').textContent")
    check("a partial range says how many of how many",
          "2" in note and str(total) in note, note)

    dim = pg.evaluate("() => { const e = document.getElementById('exportDimNote');"
                      " return e ? e.textContent : ''; }")
    check("the output dimensions are reported separately, under Size",
          "\u00d7" in dim and "GIF" in dim and "a video is always 1080" in dim, repr(dim))
    set_opts(pg, frm=0, to=total)

    print("\nSHARED CONTRACT — one Size for a GIF, one range for a GIF and a video")
    dims = pg.evaluate("() => { exSize='small'; return exDims(); }")
    check("exDims is the single source of output size",
          max(dims["w"], dims["h"]) == 320
          and abs(dims["w"] / dims["h"] - NAT[0] / NAT[1]) < 0.01, str(dims))
    check("exRange is the single source of page bounds",
          pg.evaluate("() => { exFrom=2; exTo=4; return exRange().count; }") == 3)
    # A video takes its pages and how many times round from here, never its size:
    # seen first, then made (lib/videopage.js), 1080 the short way (the owner's
    # "all yes", Dec 22). The recorder's route, the one every Chromium has.
    set_opts(pg, frm=2, to=4)
    secs = pg.evaluate("() => { exSize='small'; fps=4; exLoops=3; window.SkriblMp4.prepare = async () => null; return 3 * exLoopSeconds(); }")
    with pg.expect_download(timeout=90000) as dl:
        pg.evaluate("() => { " + browsing.MAKE_VIDEO + "; }")
    foot = pg.evaluate("() => document.getElementById('videoFoot').textContent")
    webm = open(dl.value.path(), "rb").read()
    dims = [int(v) for v in foot.split(" \u00b7 ")[1].split(" \u00d7 ")]
    mmss = f"{int(secs // 60)}:{int(secs % 60):02d}"
    check("a video is those pages, as many times round, at 1080 the short way whatever Size says",
          len(webm) > 1000 and webm[:4] == b"\x1a\x45\xdf\xa3" and min(dims) == 1080 and foot.startswith(mmss),
          f"{len(webm)} bytes; {foot}; three times {secs / 3:.2f}s")

    print("\nSCOPE — none of this reaches the payload")
    payload = pg.evaluate("() => JSON.stringify(serializeFlip())")
    for f in ("exSize", "exFrom", "exTo"):
        check(f"no '{f}' in the posted payload", f not in payload)
    check("no page errors across every export", not errs, "; ".join(errs[:2]))

    br.close()

ok = sum(1 for o, _ in results if o)
print("\n" + "=" * 60)
print(f"{ok}/{len(results)} passed")
for o, n in results:
    if not o:
        print(f"  FAILED: {n}")
raise SystemExit(0 if ok == len(results) else 1)
