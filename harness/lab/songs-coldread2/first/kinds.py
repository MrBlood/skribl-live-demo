"""Every kind of drawing that can have a song, made on what is LIVE, and every answer about each of them kept: then asked of the change (first play, second play, after the button), of live again, and of the
change with SKRIBL_SONGS_ONCE=0. Any answer that is not the same, byte for byte, is said."""
from rig import *
import hashlib, re
import rig; _png = rig._png
url = newdb("kinds"); migrate(LIVE, url)
a = serve(LIVE, url, 7111); b = serve(CHANGE, url, 7112); c = serve(CHANGE, url, 7113, SKRIBL_SONGS_ONCE=0)
P = people(CHANGE, url, ["boss", "juno", "ana"], admin=["boss"]); boss, juno, ana = P["boss"], P["juno"], P["ana"]
MADE, PAGES = {}, {}
def keep(name, sid, pid=None, who=juno): MADE[name] = (sid, pid, who)
def post(name, payload, who=juno, **more):
    pid = newpost(a, who, payload, name, **more); keep(name, sid_of(url, pid), pid, who); return pid
S = {k: wav(k, 90_000) for k in "abcdefghij"}
post("wav", drawing(1, music=tune(S["a"])))
post("same song again", drawing(2, music=tune(S["a"])))
tag = b"ID3\x03\x00\x00\x00\x00\x00\x15TIT2\x00\x00\x00\x0b\x00\x00\x00Elm Street"
post("mp3 with a tag", drawing(3, music=tune(mp3("m", tag=tag), "audio/mpeg")))
post("mp3 said audio/mp3", drawing(4, music=tune(mp3("m2"), "audio/mp3")))
post("m4a", drawing(5, music=tune(m4a("i"), "audio/mp4")))
post("x-m4a", drawing(6, music=tune(m4a("i2"), "audio/x-m4a")))
post("x-wav", drawing(7, music=tune(S["b"], "audio/x-wav")))
post("upper case, spaces round it", drawing(8, music={"data": "  " + url_of(S["c"], "audio/WAV") + " \n", "name": "x"}))
post("three songs on three pages, and one at the top", drawing(pages=[page(1, music=tune(S["d"])), page(2, music=tune(S["e"])), page(3, music=tune(S["f"]))], music=tune(S["d"])) | {"music": tune(S["d"])})
post("one song on five pages", drawing(pages=[page(i, music=tune(S["g"])) for i in range(5)]))
post("at the top alone", drawing(9) | {"music": tune(S["h"])})
post("photo and song", drawing(10, music=tune(S["i"]), photo=jpeg(1, 60)))
post("a Flip, two photos, a song", drawing(pages=[page(1, music=tune(S["i"]), photo=jpeg(2, 40)), page(2, photo=jpeg(3, 40))]))
post("nothing inside the music", drawing(11, music={"data": None, "name": "gone"}))
post("no song", drawing(12))
p1 = post("drawn back on, then changed", drawing(13, music=tune(S["j"])))
was = sid_of(url, p1)
pb = newpost(a, ana, drawing(14), "", draw_back=p1); keep("the draw-back", sid_of(url, pb), pb, ana)
s_, j_ = juno.post(a, f"/p/{p1}/edit", {"payload": drawing(15, music=tune(S["b"]))}); assert s_ == 200, j_
keep("its earlier version, kept", was, None, juno); keep("drawn back on, then changed", sid_of(url, p1), p1, juno)
post("wrapped in paper with a tune of its own", drawing(16, music=tune(S["c"])) | {"wrap": {"paper": {"see": 0}}, "wrapPaper": _png(408, 306, "#7c5cff"), "wrapPaperTune": url_of(S["e"])})
s_, j_ = ana.post(a, f"/p/{MADE['wav'][1]}/comments", {"words": "sung", "payload": drawing(17, music=tune(S["a"]))}); assert s_ == 200, j_
keep("a comment's drawing", q(url, "select skribl_id from social_comments where public_id = %s", j_["comment"])[0][0], None, ana)
s_, j_ = ana.post(a, "/you/face", {"payload": drawing(18, music=tune(S["f"]))}); assert s_ == 200, j_; keep("a face with a song", j_["face"], None, ana)
post("with words on its back", drawing(19, music=tune(S["g"])) | {"bloob": {"v": 1, "text": "Turn left\nwhere the moss begins", "look": {}, "for": "all"}})
post("words just for her", drawing(20, music=tune(S["g"])) | {"bloob": {"v": 1, "text": "mine alone", "look": {}, "for": "me"}})
# somebody signed in on the Pad itself, in no post; private; and nobody's, with its key
for vis in ("private", "unlisted", "public"):
    s_, j_ = skribl(a, juno, drawing(21, music=tune(S["h"])) | {"visibility": vis}); print("loose", vis, s_, str(j_)[:80]); s_ == 201 and keep("in no post, " + vis, j_["id"], None, juno)
s_, j_ = skribl(a, NOBODY, drawing(22, music=tune(S["h"]))); print("anonymous", s_, str(j_)[:80])
if s_ == 201: keep("nobody's", j_["id"], None, NOBODY); KEY_ = j_.get("deleteToken")
pd = post("taken down", drawing(23, music=tune(S["c"])))
# planted: as an older Skribl may have kept them
def plant(name, change, base=None):
    pid = post(name, base or drawing(24, music=tune(wav(name, 30_000))))
    sid = sid_of(url, pid)
    p = q(url, "select payload_json from skribl_posts where public_id = %s", sid)[0][0]; change(p)
    q(url, "update skribl_posts set payload_json = %s where public_id = %s", json.dumps(p), sid)
def old(p): p.pop("metadataStripped", None)
def older_mp3(p): old(p); p["frames"][0]["music"] = {"data": url_of(mp3("older", tag=tag), "audio/mpeg"), "name": "14 Elm Street.mp3", "fileName": "x.mp3"}; p["musicMeta"] = {"name": "14 Elm", "size": 3}
plant("old: not stripped", older_mp3)
def older_photo(p): old(p); p["frames"][0]["photo"] = dict(jpeg(5, 30), name="IMG_1.jpg")
plant("old: not stripped, a photo too", older_photo)
plant("old: classic, no pages", lambda p: (old(p), p.update(strokes=p["frames"][0]["strokes"], strokeGroups=p["frames"][0]["strokeGroups"], music=p["frames"][0]["music"]), p.pop("frames")))
plant("old: codecs said (an iPhone's recorder)", lambda p: p["frames"][0]["music"].update(data="data:audio/mp4;codecs=mp4a.40.2;base64," + base64.b64encode(m4a("rec")).decode()))
plant("old: 3gpp", lambda p: p["frames"][0]["music"].update(data=url_of(b"xxxxftyp3gp" + b"x" * 3000, "audio/3gpp")))
plant("old: bad base64", lambda p: p["frames"][0]["music"].update(data="data:audio/wav;base64,UklGRg"))
plant("old: base64 in lines", lambda p: p["frames"][0]["music"].update(data="data:audio/wav;base64," + re.sub("(.{76})", "\\1\n", base64.b64encode(S["a"]).decode())))
plant("old: an address in it", lambda p: p["frames"][0]["music"].update(data="https://example.com/a.mp3"))
plant("old: music is words", lambda p: p["frames"][0].update(music="la la"))
plant("old: empty data url", lambda p: p["frames"][0]["music"].update(data="data:audio/wav;base64,"))
plant("old: no kind said", lambda p: p["frames"][0]["music"].update(data="data:;base64," + base64.b64encode(S["a"]).decode()))
plant("old: a photo that says it is a sound", lambda p: p["frames"][0].update(photo={"data": url_of(S["a"])}))
plant("old: url-safe base64", lambda p: p["frames"][0]["music"].update(data="data:audio/wav;base64," + base64.urlsafe_b64encode(S["b"]).decode()))
plant("old: spaces in base64", lambda p: p["frames"][0]["music"].update(data="data:audio/wav;base64, " + base64.b64encode(S["b"]).decode()))
plant("old: two songs, one can't be read", lambda p: p["frames"].append(dict(p["frames"][0], music={"data": "data:audio/wav;base64,UklGRg"})))
plant("old: two songs, one a kind not known", lambda p: p["frames"].append(dict(p["frames"][0], music={"data": url_of(b"xxxxftyp3gp" + b"x" * 3000, "audio/3gpp")})))
plant("old: names a song by address", lambda p: p["frames"][0]["music"].update(data="/media/" + "0" * 64 + ".wav"))
s_, h_, d_ = raw(a, "POST", "/reports/down", ("kind=post&target=%s&csrf=%s&csrf_token=%s" % (pd, boss.token, boss.token)).encode(), boss.h({"Content-Type": "application/x-www-form-urlencoded"})); print("taken down", s_, h_.get("Location"))
print(len(MADE), "drawings")
def clean(d):
    d = re.sub(rb'nonce="[^"]+"|nonce-[\w-]+', b"NONCE", d); d = re.sub(rb"(csrf|CSRF)[^>]{0,120}?(content|value)=\"[^\"]+\"", b"CSRF", d); return d
KIND = {"audio/mp3": "audio/mpeg", "audio/x-wav": "audio/wav", "audio/wave": "audio/wav", "audio/vnd.wave": "audio/wav", "audio/x-m4a": "audio/mp4", "audio/m4a": "audio/mp4"}
def sung(m):
    """A sound said the one way: its kind's own name, and what its bytes are."""
    v = m.group(0).decode(); v = json.loads(v); head, _, b = v.strip().partition(",")
    k = head[5:].split(";")[0].lower()
    try: raw_ = base64.b64decode(b, validate=False)
    except ValueError: raw_ = b.encode()
    return json.dumps(["SOUND", KIND.get(k, k), head.count(";"), len(raw_), hashlib.sha256(raw_).hexdigest()]).encode()
def same(d): return re.sub(rb'"\s*data:audio/[^"]*"', sung, d)
def answers(server, full=True):
    out = {}
    for name, (sid, pid, maker) in MADE.items():
        for w, who in (("nobody", NOBODY), ("maker", maker), ("boss", boss)):
            for m in ("", "?for=edit", "?for=wrap"):
                s, h, d = who.get(server, f"/api/skribls/{sid}{m}"); d = same(d).replace(b'"metadataStripped":true,', b"")
                out[name, w, "api" + m] = (s, {k: h.get(k) for k in ("Cache-Control", "ETag", "Content-Type", "Location", "Vary")}, hashlib.sha256(d).hexdigest(), len(d))
        for path, who in ((f"/s/{sid}", NOBODY),) + (((f"/p/{pid}/again", maker), (f"/p/{pid}/drawback", boss)) if pid else ()):
            s, h, d = who.get(server, path)
            d = re.sub(rb'content="[\w.-]{30,90}"|data-skribl-csrf="[^"]*"|nonce="[^"]+"|nonce-[\w-]+|\?v=[0-9a-f]+', b"", same(d)); d = re.sub(rb'SKRIBL_CSRF_TOKEN = "[^"]+"', b"TOKEN", d); d = re.sub(rb"localhost:71\d\d", b"HOST", d).replace(b'"metadataStripped":true,', b""); PAGES.setdefault((name, path), []).append(d)
            out[name, "page" if path.startswith("/s/") else "maker" if "again" in path else "boss", path.rsplit("/", 1)[1] if pid and sid not in path else "link"] = (s, {k: h.get(k) for k in ("Cache-Control", "Content-Type")}, hashlib.sha256(d).hexdigest(), len(d))
    return out
def diff(title, x, y):
    bad = [(k, x[k], y[k]) for k in x if x[k] != y[k]]
    print(f"{title}: {len(x)} answers, {len(bad)} not the same")
    for k, p, r in bad[:40]: print("    ", k, p[0], p[3], "->", r[0], r[3], "" if p[1] == r[1] else (p[1], r[1]))
    return bad
def state(t):
    n = q(url, "select count(*) from skribl_songs")[0][0]; w = q(url, "select count(*) from skribl_posts where payload_json::text like '%%data:audio%%'")[0][0]
    print(f"  [{t}] songs kept {n}, drawings with a sound still inside {w}, held by nobody {len(orphans(url))}, named and not there {len(dangling(url))}")
state("before"); base = answers(a); bad = diff("live, asked twice", base, answers(a)); state("live")
if bad:
    import difflib
    k = next(k for k in PAGES); x, y = PAGES[k][:2]; i = next((i for i, (u, v) in enumerate(zip(x, y)) if u != v), None); print("   differs at", i, x[max(0, i-150):i+80] if i else None)
one = answers(b); diff("the change, first time", base, one); state("played on the change")
diff("the change, second time", base, answers(b))
print(boss.post(b, "/running/songs", {"after": 0})); state("button")
diff("after the button", base, answers(b)); diff("live again", base, answers(a)); diff("the change with the switch off", base, answers(c)); print("room", boss.post(b, "/running/songs", {"tidy": True})); diff("after the room is given back", base, answers(b))
print("inside still:", [n for n, (s, _p, _w) in MADE.items() if "data:audio" in json.dumps(q(url, "select payload_json from skribl_posts where public_id = %s", s)[0][0])])
for n in (7111, 7112, 7113):
    t = open(f"{WORK}/logs/server_{n}.log").read(); print(n, "log lines", len(t.splitlines()), t[-600:] if "Traceback" in t else "")
