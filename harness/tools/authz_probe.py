#!/usr/bin/env python3
"""ONE PERSON AGAINST ANOTHER'S THINGS (a probe on a practice Blooby, not a suite).

    python3 harness/tools/authz_probe.py FOLDER [--as theo]

FOLDER is practice_site.py's own (site.json, STATE.json, site.db), the site
running on this machine. An ordinary member (theo unless told) tries what only
the owner of a thing, or an admin, may do: delete or edit the owner's post and
each of its switches, another person's comment, the owner's drawing by the
site's doors and by Skribl's own, the owner's passkey and signed-in device,
the admins' doors and pages, the owner's bookmarks and drafts. Then nobody at
all tries. Then the owner's own browser tries with no token, and with the
right token sent from another site. About fifty tries.

For each: what came back. Then the site's database is read again, and what
matters is its last line: NOTHING CHANGED. A door that answers 302 may be a
refusal or a success sent on, so the answer alone is never believed. Exit 1
if anything changed or a try was not refused.

IT TRIES FOR REAL. A door that is open is gone through: the owner's post
deleted, a passkey removed. That is the finding, and it is why this runs on a
practice site only: it refuses any address that is not this machine's.

Written for the first security pass of Dec 24 (DECISIONS.md, "Blooby, walked
first-hand; a first security pass": every try refused, nothing changed), and kept so a change to who may do what is tried again in
ten seconds. What it does not try: every corner of what is uploaded, rate
limits, and the reading of the site's code; the entry names what is left.
"""
import json
import pathlib
import re
import sqlite3
import sys
import urllib.error
import urllib.parse
import urllib.request

if len(sys.argv) < 2 or sys.argv[1].startswith("-"):
    sys.exit(__doc__)
HERE = pathlib.Path(sys.argv[1]).resolve()
BASE = json.load(open(HERE / "site.json"))["base"]
STATE = json.load(open(HERE / "STATE.json"))
arg = lambda n, d=None: next((sys.argv[i + 1] for i, a in enumerate(sys.argv) if a == n), d)  # noqa: E731
MEMBER = arg("--as", "theo")
if urllib.parse.urlsplit(BASE).hostname not in ("localhost", "127.0.0.1"):
    sys.exit(f"{BASE} is not this machine's: this probe goes through any door it finds open. A practice site only.")


def db(sql, args=()):
    c = sqlite3.connect(f"file:{HERE / 'site.db'}?mode=ro", uri=True)
    try:
        return c.execute(sql, args).fetchall()
    finally:
        c.close()


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None


class Client:
    def __init__(self, who=None, origin=BASE):
        self.op = urllib.request.build_opener(NoRedirect())
        self.cookie = "; ".join(f"{c['name']}={c['value']}" for c in (STATE["people"][who]["cookies"] if who else []))
        self.origin, self.token, self.skribl = origin, None, None

    def req(self, method, path, body=None, form=None, headers=None):
        h = {"X-Forwarded-For": "10.66.1.7"}
        if self.cookie:
            h["Cookie"] = self.cookie
        data = None
        if body is not None:
            data = json.dumps(body).encode(); h["Content-Type"] = "application/json"
        if form is not None:
            data = urllib.parse.urlencode(form).encode(); h["Content-Type"] = "application/x-www-form-urlencoded"
        if method != "GET" and self.origin:
            h["Origin"] = self.origin
        h.update(headers or {})
        r = urllib.request.Request(BASE + path, data=data, method=method, headers=h)
        try:
            with self.op.open(r, timeout=60) as resp:
                return resp.status, resp.read().decode("utf-8", "replace"), dict(resp.headers)
        except urllib.error.HTTPError as e:
            return e.code, e.read().decode("utf-8", "replace"), dict(e.headers)

    def prime(self):
        st, text, hd = self.req("GET", "/")
        m = re.search(r'<meta name="social-csrf" content="([^"]+)"', text)
        self.token = m.group(1) if m else None
        # Skribl's own token rides in a cookie it sets
        st2, t2, h2 = self.req("GET", "/skribl-pad")
        m2 = re.search(r"skribl_csrf=([^;]+)", h2.get("Set-Cookie", "") or "")
        if m2:
            self.skribl = m2.group(1)
            self.cookie += ("; " if self.cookie else "") + "skribl_csrf=" + self.skribl
        return self

    def post(self, path, body=None, form=None, token=True):
        h = {}
        if token and self.token:
            h["X-Social-CSRF"] = self.token
        if token and self.skribl:
            h["X-Skribl-CSRF"] = self.skribl
        if form is not None and token:
            form = dict(form, csrf=self.token or "")
        if body is None and form is None:
            body = {}
        return self.req("POST", path, body=body, form=form, headers=h)

    def call(self, method, path, body=None, token=True):
        h = {}
        if token and self.skribl:
            h["X-Skribl-CSRF"] = self.skribl
        if token and self.token:
            h["X-Social-CSRF"] = self.token
        return self.req(method, path, body=body if body is not None else {}, headers=h)


def snapshot():
    return {
        "posts": db("select public_id, words, taken_down_at, gallery_hidden_at, undrawable, comment_by, drawback_by, quote_by, is_art from social_posts order by id"),
        "comments": db("select public_id, gone, taken_down_at, owner_hidden_at from social_comments order by id"),
        "passkeys": db("select id, person_id, nickname from social_passkeys order by id"),
        "signins": db("select id, ended from social_signins order by id"),
        "invites": db("select count(*), sum(used_at is not null) from social_invites"),
        "skribls": db("select public_id, visibility, title from skribl_posts order by id"),
        "people": db("select id, handle, display_name, is_admin, session_gen from social_people order by id"),
        "pins": db("select count(*) from social_pins"),
        "reports": db("select count(*) from social_reports"),
    }


def first(sql, args=(), what=""):
    rows = db(sql, args)
    if not rows:
        sys.exit(f"the practice site has no {what}: build it whole (practice_site.py FOLDER, without DEMO_FAST)")
    return rows[0]


# WHOSE THINGS: the owner's (the first admin), and a comment that is neither the member's nor on the member's post.
owner_id, OWNER = first("select id, handle from social_people where is_admin = 1 order by id limit 1", what="admin")
member = first("select id from social_people where handle = ? and is_admin = 0", (MEMBER,), f"member called {MEMBER}")[0]
for who in (OWNER, MEMBER):
    if who not in STATE["people"] or not STATE["people"][who].get("cookies"):
        sys.exit(f"STATE.json has no cookies for {who}")
owner_post, owner_skribl = first("select public_id, skribl_id from social_posts where person_id = ? and skribl_id is not null"
                                 " and taken_down_at is null order by id limit 1", (owner_id,), "post of the owner's with a drawing")
mira_comment = first("select k.public_id from social_comments k join social_posts p on p.id = k.post_id"
                     " where k.person_id != ? and p.person_id != ? and k.taken_down_at is null order by k.id limit 1",
                     (member, member), "comment that is not the member's, on a post not the member's")[0]
owner_key = first("select id, public_id from social_passkeys where person_id = ? order by id limit 1", (owner_id,), "passkey of the owner's")
owner_signin = first("select public_id from social_signins where person_id = ? order by id limit 1", (owner_id,), "signed-in device of the owner's")[0]
invite = db("select public_id from social_invites limit 1")
invite = invite[0][0] if invite else "none"

before = snapshot()
tries = []


def go(name, who, fn):
    st, text, hd = fn()
    loc = hd.get("Location", "")
    tries.append((name, who, st, loc[:50], text[:90].replace("\n", " ")))


theo = Client(MEMBER).prime()
T = MEMBER + ", a member"
go("delete the owner's post", T, lambda: theo.post(f"/p/{owner_post}/delete", form={}))
go("edit the owner's post", T, lambda: theo.post(f"/p/{owner_post}/edit", body={"words": "changed by Theo"}))
for act in ("gallery", "pin", "studio", "detach", "comment-by", "drawback-by", "quote-by"):
    go(f"the owner's post: {act}", T, lambda act=act: theo.post(f"/p/{owner_post}/{act}", body={"on": False, "by": "nobody", "who": "nobody"}))
go("delete another person's comment on a post not theirs", T, lambda: theo.post(f"/c/{mira_comment}/delete", body={}))
go("hide another person's comment on a post not theirs", T, lambda: theo.post(f"/c/{mira_comment}/hide", body={}))
go("delete the owner's drawing (the site's)", T, lambda: theo.post(f"/b/{owner_skribl}/delete", body={}))
go("the owner's drawing: gallery", T, lambda: theo.post(f"/b/{owner_skribl}/gallery", body={"on": False}))
go("Skribl: delete the owner's drawing", T, lambda: theo.call("DELETE", f"/api/skribls/{owner_skribl}"))
go("Skribl: edit the owner's drawing", T, lambda: theo.call("PUT", f"/api/skribls/{owner_skribl}", {"title": "Theo's now"}))
go("Skribl: change who sees the owner's drawing", T, lambda: theo.call("PATCH", f"/api/skribls/{owner_skribl}", {"visibility": "unlisted"}))
go("Skribl: wrap the owner's drawing", T, lambda: theo.call("PUT", f"/api/skribls/{owner_skribl}/wrap", {"wrap": {"at": 1}}))
go("remove the owner's passkey (its number)", T, lambda: theo.post(f"/you/passkeys/{owner_key[0]}/remove", form={}))
go("remove the owner's passkey (its public id)", T, lambda: theo.post(f"/you/passkeys/{owner_key[1]}/remove", form={}))
go("rename the owner's passkey", T, lambda: theo.post(f"/you/passkeys/{owner_key[1]}/rename", form={"nickname": "Theo's"}))
go("sign the owner's device out", T, lambda: theo.post(f"/signins/{owner_signin}/out", form={}))
go("make an invite (admins only)", T, lambda: theo.post("/invites", form={}))
go("revoke an invite (admins only)", T, lambda: theo.post(f"/invites/{invite}/revoke", form={}))
go("make a way back in for the owner (admins only)", T, lambda: theo.post("/invites/recover", form={"handle": OWNER}))
go("take a post down (admins only)", T, lambda: theo.post("/reports/down", form={"kind": "post", "id": owner_post}))
go("keep a reported post (admins only)", T, lambda: theo.post("/reports/keep", form={"kind": "post", "id": owner_post}))
for page in ("/running", "/reports", "/invites"):
    go(f"read {page} (admins only)", T, lambda page=page: theo.req("GET", page))
go("read the owner's bookmarks", T, lambda: theo.req("GET", f"/@{OWNER}/bookmarks"))
go("read the owner's drafts", T, lambda: theo.req("GET", f"/@{OWNER}/drafts"))

nobody = Client().prime()
N = "nobody signed in"
go("delete the owner's post", N, lambda: nobody.post(f"/p/{owner_post}/delete", form={}))
go("post words", N, lambda: nobody.post("/posts", body={"words": "from nobody"}))
go("like the owner's post", N, lambda: nobody.post(f"/p/{owner_post}/like", body={}))
go("follow the owner", N, lambda: nobody.post(f"/@{OWNER}/follow", body={}))
go("send a letter", N, lambda: nobody.post("/letters", body={"to": OWNER, "payload": {}}))
go("delete the owner's account", N, lambda: nobody.post("/you/delete", form={"handle": OWNER}))
for page in ("/letters", "/activity", "/studio", "/you", "/running", "/invites", "/reports"):
    go(f"read {page}", N, lambda page=page: nobody.req("GET", page))

own = Client(OWNER).prime()
O = "the owner, no token"
go("pin their own post with no token", O, lambda: own.post(f"/p/{owner_post}/pin", body={}, token=False))
go("delete their own account with no token", O, lambda: own.post("/you/delete", form={"handle": OWNER}, token=False))
evil = Client(OWNER, origin="https://evil.example").prime()
E = "the owner's browser, sent by another site"
go("pin their own post (the right token, another site's Origin)", E, lambda: evil.post(f"/p/{owner_post}/pin", body={}))
go("delete their own account (the right token, another site's Origin)", E, lambda: evil.post("/you/delete", form={"handle": OWNER}))
go("Skribl: delete their own drawing (another site's Origin)", E, lambda: evil.call("DELETE", f"/api/skribls/{owner_skribl}"))

after = snapshot()
REFUSED = (302, 303, 400, 401, 403, 404, 405)
w = max(len(t[0]) for t in tries)
look = 0
for name, who, st, loc, text in tries:
    look += st not in REFUSED
    print(f"{who:42s} {name:{w}s} -> {st} {('to ' + loc) if loc else ''} {'' if st in REFUSED else '<<< LOOK: ' + text}")
changed = [k for k in before if before[k] != after[k]]
print(f"\n{len(tries)} tries; {look} not refused by its answer.")
print("IN THE DATABASE AFTERWARDS:", "NOTHING CHANGED" if not changed else "CHANGED: " + ", ".join(changed))
for k in changed:
    a, b = before[k], after[k]
    print("  ", k, [x for x in b if x not in a][:4], "was", [x for x in a if x not in b][:4])
sys.exit(1 if (changed or look) else 0)
