#!/usr/bin/env python3
"""Words typed for a post are the drawing's they were typed for, and go where it goes.

The title and the caption somebody has typed on the Post sheet and not posted
yet are kept with the drawing in this browser's own copy, and a reload lays
them back. THREE DOORS DROPPED THEM (the first cold read of the two-tabs photo
fix guessed one, Dec 25; the others were read off the code, and all three were
made to happen before they were mended):

  * "OPEN IT", answering "Another drawing is waiting": the drawing on screen
    goes to Drafts first, and went without its words; the page then reloads,
    and they were in no copy at all. Both editors.
  * "KEEP FOR LATER", on the Pad: the waiting drawing was filed without the
    words its copy held, and the copy removed. (Flip files the whole copy.)
  * A DRAFT OPENED over a drawing: the drawing went to Drafts without its
    words, and they stayed on the sheet, now the opened draft's (the developer
    audit's twelfth, which was mended for a file and not here). Both editors.

Now a draft carries them: they go to Drafts with the drawing, and are on the
sheet again when it opens. AND THEY GO NOWHERE ELSE: not in a post, not in the
menu's Save as a file, not in a file saved from the list of drafts.

Each editor is driven the same way here, the buttons a person presses.
POSTWORDS_ED=Pad or Flip runs one (calibration).
"""
import json
import os
import sys

BASE = os.environ.get("SKRIBL_BASE", "http://127.0.0.1:5001")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from assertions import make_check  # noqa: E402

try:
    from playwright.sync_api import sync_playwright
except ImportError as exc:
    print(f"SUITE-SKIPPED: {exc}")
    print("No assertions were executed. This is NOT evidence that words typed for a post are kept.")
    raise SystemExit(77)

results = []
check = make_check(results, with_detail=True)
WHICH = os.environ.get("POSTWORDS_ED", "")
ED = {
    "Pad": {"path": "/skribl-pad", "canvas": "#canvas", "key": "skribl_autosave_v1", "boot": "pad", "kept": "() => draftIsDurable()",
            "lines": "() => strokes.filter(p => p.start).length", "file": "() => serializeSkribl({ draft: true })", "sent": "() => serializeSkribl()"},
    "Flip": {"path": "/flip", "canvas": "#pad", "key": "skribl_flip_autosave_v1", "boot": "flip", "kept": "() => !_flipDirty",
             "lines": "() => frames.flatMap(f => f.strokes).filter(p => p.start).length", "file": "() => serializeFlip()", "sent": "() => buildSharePayload()"},
}
SHEET = "() => ({ title: document.getElementById('postTitleInput').value, caption: document.getElementById('postCaptionInput').value })"
BAR = "() => [...document.querySelectorAll('.othertab')].some(b => !b.hidden)"
NONE = {"title": "", "caption": ""}


def until(pg, question, arg=None, timeout=10000):
    try:
        pg.wait_for_function(question, arg=arg, timeout=timeout)
        return True
    except Exception:  # noqa: BLE001 -- the row says what is there
        return False


class Tab:
    def __init__(self, ctx, ed, url=None):
        self.ed, self.e, self.errs = ed, ED[ed], []
        self.pg = ctx.new_page()
        self.pg.on("pageerror", lambda x: self.errs.append(str(x)[:160]))
        self.pg.set_viewport_size({"width": 1100, "height": 860})
        self.go(url)

    def go(self, url=None):
        self.pg.goto(BASE + (url or self.e["path"]), wait_until="load")
        self.booted()

    def booted(self):
        until(self.pg, f"() => window.__skriblBoot && window.__skriblBoot.{self.e['boot']} && !!window.SkriblSavedDrafts && !!document.getElementById('postCaptionInput')", timeout=20000)
        self.pg.evaluate("() => { if (window.SkriblHints) SkriblHints.hide(); }")

    def line(self, dx, dy=0):
        bx = self.pg.locator(self.e["canvas"]).bounding_box()
        x, y = bx["x"] + bx["width"] / 2 + dx, bx["y"] + bx["height"] / 2 + dy
        self.pg.mouse.move(x, y)
        self.pg.mouse.down()
        for k in range(12):
            self.pg.mouse.move(x + k * 5, y + (k % 5) * 4)
        self.pg.mouse.up()
        self.pg.wait_for_timeout(200)
        if self.ed == "Pad" and self.pg.evaluate("() => recording"):
            self.pg.click("#recordBtn")
            until(self.pg, "() => !recording", timeout=4000)
        return self

    def types(self, title, caption):
        """Typed on the Post sheet, a letter at a time, and the sheet put away unposted."""
        self.pg.click("#postBtn")
        until(self.pg, "() => { const c = document.getElementById('postTitleInput'); return c && c.offsetParent; }", timeout=6000)
        self.pg.wait_for_timeout(300)
        if self.pg.locator("#postCaptionAdd").is_visible():   # (the caption folds: "Add a caption")
            self.pg.click("#postCaptionAdd")
        until(self.pg, "() => { const c = document.getElementById('postCaptionInput'); return c && c.offsetParent; }", timeout=6000)
        self.pg.fill("#postTitleInput", "")
        self.pg.type("#postTitleInput", title)
        self.pg.type("#postCaptionInput", caption)
        self.pg.keyboard.press("Escape")
        self.pg.wait_for_timeout(400)
        return self.kept()

    def kept(self):
        self.pg.wait_for_timeout(100)
        until(self.pg, self.e["kept"], timeout=8000)
        return self

    def sheet(self):
        return self.pg.evaluate(SHEET)

    def drafts(self):
        """What is in Drafts: each draft's own words for a post, the newest first."""
        return self.pg.evaluate("""async () => { const S = SkriblSavedDrafts, out = [];
          for (const d of await S.list()) { const r = await window.SkriblDraftStore.get('saved:' + d.id); out.push({ id: d.id, title: d.title, post: (r && r.payload && r.payload.post) || null }); }
          return out; }""")


MINE, THEIRS = {"title": "Lanterns", "caption": "A walk by the harbour"}, {"title": "The other one", "caption": "Written last night"}

with sync_playwright() as p:
    b = p.chromium.launch()
    for ed in ED:
        if WHICH and WHICH != ed:
            continue
        print(f"\nWORDS FOR A POST -- {ed}")
        # Two tabs, a drawing and its words in each; both closed. The newest opens, the other is asked about.
        ctx = b.new_context()
        a, t = Tab(ctx, ed), Tab(ctx, ed)
        a.line(-150).types(**THEIRS)
        t.line(80).types(**MINE)
        errs = a.errs + t.errs
        a.pg.close()
        t.pg.close()
        c = Tab(ctx, ed)
        until(c.pg, BAR, timeout=2500)
        came = c.sheet()
        with c.pg.expect_navigation(wait_until="load", timeout=30000):
            c.pg.click(".othertab-open")
        c.booted()
        until(c.pg, f"() => ({c.e['lines']})().length !== 0 && ({c.e['lines']})() > 0", timeout=8000)
        there, filed = c.sheet(), c.drafts()
        # WHICHEVER WAS SAVED LAST OPENS FIRST (verify_twotabs holds which); what is held here is that each drawing's
        # words are its own. (Main red once, Dec 26, on a commit of notes alone: the first tab's save came after the
        # second's, both drawings and their words safe, and the row had asked for the one order.)
        first, other = (THEIRS, MINE) if came == THEIRS else (MINE, THEIRS)
        check(f"{ed}: Open it: the drawing on screen goes to Drafts with the words typed for its post, and the other's own are on the sheet",
              came == first and there == other and [d["post"] for d in filed] == [first], json.dumps({"on the sheet": came, "in Drafts": filed, "then": there}))
        # That draft opened over the other: each drawing's words go with it.
        c.go(f"{c.e['path']}?draft={filed[0]['id']}" if filed else None)
        until(c.pg, BAR, timeout=2500)
        c.pg.click(".sdrafts-ask .othertab-open")
        until(c.pg, "() => !document.querySelector('.sdrafts-ask') || document.querySelector('.sdrafts-ask').hidden", timeout=6000)
        c.pg.wait_for_timeout(500)
        there, filed2 = c.sheet(), c.drafts()
        check(f"{ed}: a draft opened over a drawing: its words are on the sheet, and the drawing that made way took its own to Drafts",
              there == first and sorted(json.dumps(d["post"], sort_keys=True) for d in filed2) == sorted(json.dumps(w, sort_keys=True) for w in (MINE, THEIRS)),
              json.dumps({"on the sheet": there, "in Drafts": filed2}))
        c.kept()
        # NOWHERE ELSE: a post (which carries its caption as its caption, and no copy of the sheet), the menu's file, a
        # file from the list.
        out = c.pg.evaluate(f"""async ([id, word]) => {{ const has = (d) => JSON.stringify(d).indexOf(word) >= 0;
          let saved = null; const make = URL.createObjectURL; URL.createObjectURL = (b) => {{ saved = b; return make.call(URL, b); }};
          const click = HTMLAnchorElement.prototype.click; HTMLAnchorElement.prototype.click = function () {{}};
          try {{ await SkriblSavedDrafts.saveFile({{ id }}); }} finally {{ HTMLAnchorElement.prototype.click = click; URL.createObjectURL = make; }}
          const text = saved ? await saved.text() : '';
          return {{ post: 'post' in ({c.e['sent']})(), file: has(({c.e['file']})()), 'a file from Drafts': text.indexOf(word) >= 0, 'that file is a drawing': text.indexOf('"frames"') >= 0 }}; }}""",
                            [filed[0]["id"] if filed else "", first["caption"]])
        check(f"{ed}: ...and they go nowhere else: not in a post, nor in a file, the menu's or one saved from the list of drafts",
              out == {"post": False, "file": False, "a file from Drafts": False, "that file is a drawing": True}, json.dumps(out))
        # A draft with none leaves none on the sheet.
        plain = c.pg.evaluate("""async (id) => { const r = await SkriblDraftStore.get('saved:' + id), p = Object.assign({}, r.payload); delete p.post; delete p.takes;
          (p.frames[0].strokes || []).forEach(q => { q.y += 40; }); return SkriblSavedDrafts.keep(r.kind, 'No words', p).then(() => SkriblSavedDrafts.list()).then(l => l.find(d => d.title === 'No words').id); }""",
                              filed[0]["id"] if filed else "")
        c.go(f"{c.e['path']}?draft={plain}")
        until(c.pg, BAR, timeout=2500)
        c.pg.click(".sdrafts-ask .othertab-open")
        until(c.pg, "() => !document.querySelector('.sdrafts-ask') || document.querySelector('.sdrafts-ask').hidden", timeout=6000)
        c.pg.wait_for_timeout(500)
        there = c.sheet()
        check(f"{ed}: ...a draft with no words of its own leaves none on the sheet", there == NONE, json.dumps(there))
        errs += c.errs
        ctx.close()

        # KEEP FOR LATER: the waiting drawing is filed with its words, and opened from Drafts it has them.
        ctx = b.new_context()
        a, t = Tab(ctx, ed), Tab(ctx, ed)
        a.line(-150).types(**THEIRS)
        t.line(80).kept()
        a.pg.close()
        t.pg.close()
        c = Tab(ctx, ed)
        until(c.pg, BAR, timeout=2500)
        c.pg.click(".othertab-later")
        until(c.pg, "() => SkriblSavedDrafts.list().then(l => l.length === 1)", timeout=6000)
        filed, mine = c.drafts(), c.sheet()
        c.pg.evaluate("(k) => { localStorage.removeItem(k); localStorage.removeItem(k + ':owner'); }", c.e["key"])
        c.pg.evaluate("() => { window.addEventListener('pagehide', (e) => e.stopImmediatePropagation(), true); }")
        c.go(f"{c.e['path']}?draft={filed[0]['id']}" if filed else None)
        if c.pg.evaluate(BAR):
            c.pg.click(".sdrafts-ask .othertab-open")
        c.pg.wait_for_timeout(900)
        there = c.sheet()
        check(f"{ed}: Keep for later: the waiting drawing is in Drafts with the words typed for its post, this one's sheet as it was; opened, they are on the sheet",
              [d["post"] for d in filed] == [THEIRS] and mine == NONE and there == THEIRS, json.dumps({"in Drafts": filed, "this one's": mine, "opened": there}))
        errs += c.errs
        ctx.close()
        check(f"{ed}: no page errors", not errs, str(errs[:3]))
    b.close()

bad = [r for r in results if not r[0]]
print(f"\n{len(results) - len(bad)}/{len(results)} passed" + ("" if not bad else "  FAILURES: " + "; ".join(r[1] for r in bad)))
sys.exit(1 if bad else 0)
