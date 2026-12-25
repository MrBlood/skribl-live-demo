#!/usr/bin/env python3
"""THE TOUR (not a suite): every page of a practice Blooby, as one person,
photographed whole, with what broke.

    python3 harness/tools/tour.py FOLDER WHO [--only name,name] [--sizes phone,desk]
                                  [--schemes light,dark] [--ids FILE] [--out DIR]

FOLDER is practice_site.py's own (site.json, STATE.json, site.db), the site
running. WHO is a handle in its STATE.json (owner, mira, juno, theo...), or
`stranger` for nobody signed in. For each of some forty-five addresses (Home,
the Gallery, BloobToob, the Studio, Activity, letters, search with something
and with nothing, You and its pages, a profile of one's own and of another,
a post that is quiet, one of words alone, one with a thread, a comment's own
page, the link page, the Pad, Flip, sign-in, and three that are not there):
a picture of the whole page, the page's own errors, every answer of 400 or
more, pictures that did not load, whether the page is wider than its screen,
and controls under 30px. One line a page as it goes, and report.json at the
end, in OUT (FOLDER/tour/WHO unless told).

    --sizes     phone (402 by 874, the owner's glass), app, phone360, tablet,
                laptop, desk; the phones and the tablet are touch screens.
                Default phone,desk. `app` is the owner's phone AS THE HOME
                SCREEN APP FRAMES A PAGE (tools/ownphone.py: 402 by 812, the
                home bar's 34px kept at the foot, the page scrolling in its
                frame): what stands on a screen's foot is judged there. Its
                pictures are the first screen alone, since the page itself
                never scrolls there.
    --schemes   light, dark. Default both.
    --ids FILE  which post, comment and drawing to open, as JSON (post,
                post_quiet, post_words, post_busy, comment, skribl, other);
                without it they are read off the site's own database.

Written for the walk of Dec 24 ("Does it work?  Is it beautiful?"), and kept
for the white glove (docs/THREE-DAYS.md, 6: every screen, empty and full,
light and dark, at 360 and 402 wide, a tablet, a laptop and a desk). A page
is "empty" as somebody new and "full" as the owner: run it as both. It reads
and photographs; it presses nothing and changes nothing. About two minutes a
person at two sizes and two schemes.
"""
import json
import os
import pathlib
import sqlite3
import sys
import time

from playwright.sync_api import sync_playwright

import ownphone

ROOT = str(pathlib.Path(__file__).resolve().parents[2])
if len(sys.argv) < 3 or sys.argv[1].startswith("-") or sys.argv[2].startswith("-"):
    sys.exit(__doc__)
HERE = pathlib.Path(sys.argv[1]).resolve()
SITE = json.load(open(HERE / "site.json"))
STATE = json.load(open(HERE / "STATE.json"))
BASE = SITE["base"]
arg = lambda n, d=None: next((sys.argv[i + 1] for i, a in enumerate(sys.argv) if a == n), d)  # noqa: E731
WHO = sys.argv[2]
OUT = pathlib.Path(arg("--out", str(HERE / "tour"))).resolve() / WHO
if str(OUT).startswith(ROOT + os.sep):
    sys.exit("OUT is inside the repository: a tour's pictures are scratch. Name a folder outside it.")
ONLY = set((arg("--only") or "").split(",")) - {""}
SIZES = (arg("--sizes") or "phone,desk").split(",")
SCHEMES = (arg("--schemes") or "light,dark").split(",")
SCREENS = {"phone": dict(viewport={"width": 402, "height": 874}, is_mobile=True, has_touch=True, device_scale_factor=1),
           "app": dict(ownphone.SCREEN, device_scale_factor=1),
           "phone360": dict(viewport={"width": 360, "height": 780}, is_mobile=True, has_touch=True, device_scale_factor=1),
           "tablet": dict(viewport={"width": 820, "height": 1180}, is_mobile=True, has_touch=True, device_scale_factor=1),
           "laptop": dict(viewport={"width": 1280, "height": 800}, device_scale_factor=1),
           "desk": dict(viewport={"width": 1920, "height": 1080}, device_scale_factor=1)}
for s in SIZES:
    if s not in SCREENS:
        sys.exit(f"no size called {s!r}: " + ", ".join(SCREENS))


def find_ids():
    """Which post, comment and drawing to open, read off the practice site's own database (SQLite)."""
    c = sqlite3.connect(f"file:{HERE / 'site.db'}?mode=ro", uri=True)
    one = lambda sql, a=(): (c.execute(sql, a).fetchone() or [None])[0]  # noqa: E731
    me = one("select id from social_people where handle = ?", (WHO,)) or 0
    live = "taken_down_at is null"
    ids = {
        # somebody else with posts: Mira, whom demo_people.py always makes, or whoever has the most
        "other": one("select handle from social_people where id != ? and is_admin = 0 and taken_down_at is null"
                     " order by (handle = 'mira') desc, (select count(*) from social_posts p where p.person_id = social_people.id) desc"
                     " limit 1", (me,)),
        "post": one(f"select public_id from social_posts where skribl_id is not null and {live}"
                    " order by (person_id = ?) desc, id desc limit 1", (me,)),
        "post_words": one(f"select public_id from social_posts where skribl_id is null and is_quote = 0 and {live} order by id desc limit 1"),
        "post_busy": one("select p.public_id from social_posts p join social_comments k on k.post_id = p.id"
                         " where p.taken_down_at is null group by p.id order by count(*) desc limit 1"),
        "post_quiet": one("select p.public_id from social_posts p where p.skribl_id is not null and p.taken_down_at is null"
                          " and not exists (select 1 from social_comments k where k.post_id = p.id)"
                          " and not exists (select 1 from social_posts d where d.drawn_on_id = p.id) order by p.id desc limit 1"),
        "comment": one(f"select public_id from social_comments where {live} and post_id is not null order by id desc limit 1"),
        "skribl": one(f"select skribl_id from social_posts where skribl_id is not null and {live} order by id desc limit 1"),
    }
    c.close()
    return {k: v for k, v in ids.items() if v}


def pages(ids):
    me = "@" + WHO
    other = "@" + ids.get("other", "mira")
    p = [("home", "/"), ("gallery", "/explore"), ("gallery-following", "/explore?show=following"), ("bloobtoob", "/bloobtoob"),
         ("studio", "/studio"), ("activity", "/activity"), ("letters", "/letters"), ("letters-write", "/letters/write"),
         ("search", "/search"), ("search-sun", "/search?q=sun"), ("search-nothing", "/search?q=zzzqqq"),
         ("you", "/you"), ("you-edit", "/you/edit"), ("you-page", "/you/page"), ("invites", "/invites"),
         ("profile-mine", "/" + me), ("profile-mine-gallery", f"/{me}/gallery"), ("profile-mine-likes", f"/{me}/likes"),
         ("profile-mine-bookmarks", f"/{me}/bookmarks"), ("profile-mine-drafts", f"/{me}/drafts"),
         ("profile-other", "/" + other), ("profile-other-gallery", f"/{other}/gallery"),
         ("letters-with", f"/letters/{other}"),
         ("make-yours", "/make/yours"), ("watch", "/watch"), ("how", "/how"),
         ("privacy", "/privacy"), ("terms", "/terms"), ("rules", "/rules"),
         ("running", "/running"), ("reports", "/reports"),
         ("library", "/library"), ("skribl-gallery", "/gallery"),
         ("signin", "/signin"), ("join", "/join"), ("recover", "/recover"), ("pad", "/skribl-pad"), ("flip", "/flip"),
         ("not-there", "/nothing-here"), ("post-not-there", "/p/doesnotexist"), ("person-not-there", "/@nobody_here")]
    for k in ("post", "post_quiet", "post_words", "post_busy", "comment"):
        if ids.get(k):
            kind = "c" if k == "comment" else "p"
            p.append((k.replace("_", "-"), f"/{kind}/{ids[k]}"))
    if ids.get("post"):
        p += [("post-comments", f"/p/{ids['post']}/comments"), ("post-drawbacks", f"/p/{ids['post']}/draw-backs"),
              ("post-edit", f"/p/{ids['post']}/edit")]
    if ids.get("skribl"):
        p.append(("link-page", f"/s/{ids['skribl']}"))
    return p


CHECK = """() => { const d = document.documentElement, out = {};
  out.wide = d.scrollWidth - innerWidth;
  out.title = document.title;
  out.broken = [...document.images].filter(i => i.complete && !i.naturalWidth && i.getAttribute('src')).map(i => i.getAttribute('src').slice(0, 80));
  out.h = d.scrollHeight;
  const vis = e => { const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0; };
  out.small = [...document.querySelectorAll('a, button, [role=button], input, select, textarea')].filter(vis)
     .map(e => { const r = e.getBoundingClientRect(); return [Math.round(r.width), Math.round(r.height), (e.getAttribute('aria-label') || e.textContent || e.id || e.className || '').trim().slice(0, 28)]; })
     .filter(x => x[0] < 30 || x[1] < 30).slice(0, 8);
  out.words = (document.body.innerText || '').trim().length;
  return out; }"""


def main():
    ids = json.load(open(arg("--ids"))) if arg("--ids") else find_ids()
    print("opening:", ids, flush=True)
    report = {}
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        for size in SIZES:
            for scheme in SCHEMES:
                ctx = b.new_context(color_scheme=scheme, **SCREENS[size])
                if size == "app":
                    ownphone.dress(ctx)
                if WHO != "stranger":
                    ctx.add_cookies(STATE["people"][WHO]["cookies"])
                pg = ctx.new_page()
                if size == "app":
                    ownphone.frame(pg)
                errs, bad = [], []
                pg.on("pageerror", lambda e: errs.append(str(e)[:200]))
                pg.on("console", lambda m: errs.append("console: " + m.text[:200]) if m.type == "error" else None)
                pg.on("response", lambda r: bad.append(f"{r.status} {r.url.replace(BASE, '')[:90]}") if r.status >= 400 else None)
                folder = OUT / f"{size}-{scheme}"
                folder.mkdir(parents=True, exist_ok=True)
                for name, path in pages(ids):
                    if ONLY and name not in ONLY:
                        continue
                    del errs[:], bad[:]
                    t0 = time.time()
                    try:
                        resp = pg.goto(BASE + path, wait_until="load", timeout=30000)
                        pg.wait_for_timeout(1500)
                        got = pg.evaluate(CHECK)
                        got["status"] = resp.status if resp else None
                        got["at"] = pg.url.replace(BASE, "")
                        # The app's page scrolls in its own frame: its picture is the first screen, where the foot is judged.
                        pg.screenshot(path=str(folder / f"{name}.png"), full_page=size != "app")
                    except Exception as exc:  # noqa: BLE001
                        got = {"stopped": str(exc).splitlines()[0][:200]}
                    got["errors"], got["bad"], got["s"] = list(errs), list(bad), round(time.time() - t0, 1)
                    report[f"{size}-{scheme}/{name}"] = got
                    flag = [k for k in ("stopped",) if got.get(k)] + (["ERR"] if got["errors"] else []) + (["HTTP"] if got["bad"] else []) \
                        + (["WIDE"] if (got.get("wide") or 0) > 1 else []) + (["IMG"] if got.get("broken") else [])
                    print(f"{size}-{scheme:5s} {name:24s} {str(got.get('status')):4s} {str(got.get('at'))[:34]:34s} h={got.get('h')} words={got.get('words')} {' '.join(flag)}", flush=True)
                ctx.close()
        b.close()
    json.dump(report, open(OUT / "report.json", "w"), indent=1)
    print("pictures and report.json in", OUT)


main()
