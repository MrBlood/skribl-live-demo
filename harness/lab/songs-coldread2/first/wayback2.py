"""The way back and forward again, one after the other: a day of this version (songs moved, new ones put in the table), then what is LIVE in its place (or this with SKRIBL_SONGS_ONCE=0), where everything is done to those drawings, then this again.
After each: every drawing and draft has the song its maker gave it last, no song is held by nobody, none is named and not there."""
import hashlib
from rig import *
for back in ("live", "switched off"):
    url = newdb("wb"); migrate(LIVE, url); a = serve(LIVE, url, 7300); P = people(LIVE, url, ["boss", "juno", "ana", "ben"], admin=["boss"]); boss, juno, ana, ben = (P[x] for x in ("boss", "juno", "ana", "ben")); R = [wav(f"wb {back} {i}", 200_000) for i in range(5)]; new = wav(f"wb {back} new", 90_000); H = {hashlib.sha256(r).hexdigest(): i for i, r in enumerate(R)} | {hashlib.sha256(new).hexdigest(): "new"}
    OPS = ["edit_same", "edit_new", "edit_none", "delete", "studio", "wrap", "answer", "comment", "again", "hide", "nothing", "edit_named"]
    made = {op: [newpost(a, juno, drawing(k, 90, music=tune(R[(i + k) % 5])), op) for k in range(2)] for i, op in enumerate(OPS)}; a.stop()
    want = {p: (i + k) % 5 for i, op in enumerate(OPS) for k, p in enumerate(made[op])}; drafts = []
    def heard(j):
        try: v = ((j["skribl"] if "skribl" in j else j)["frames"][0].get("music") or {}).get("data")
        except (KeyError, TypeError): return "NO DRAWING"
        return None if not v else H.get(hashlib.sha256(base64.b64decode(v.partition(",")[2])).hexdigest(), "ANOTHER") if v.startswith("data:") else "AN ADDRESS"
    def look(s, when):
        bad = [(p, w, g) for p, w in want.items() for g in [heard(json.loads(juno.get(s, f"/api/skribls/{sid_of(url, p)}")[2]))] if g != w]
        ds = [heard(json.loads(juno.get(s, f"/api/drafts/{d['id']}")[2])["payload"]) for d in json.loads(juno.get(s, "/api/drafts")[2])["items"]]; time.sleep(.3)
        print(f"   {when:34} {len(want)} drawings, not as saved: {bad}; drafts {sorted(ds, key=str)} (should be {sorted(drafts, key=str)}); held by nobody {len(orphans(url))}; named and not there {len(dangling(url))}; songs kept {q(url, 'select count(*) from skribl_songs')[0][0]}, inside {q(url, 'select count(*) from skribl_posts where payload_json::text like %s', '%data:audio%')[0][0]}")
    print("back to", back); c = serve(CHANGE, url, 7301); print("  moved", boss.post(c, "/running/songs", {"after": 0})[1]["moved"]); p = newpost(c, ana, drawing(5, music=tune(R[0])), "new that day"); want[p] = 0; look(c, "after a day of this one"); c.stop()
    s = serve(LIVE if back == "live" else CHANGE, url, 7302, **({} if back == "live" else {"SKRIBL_SONGS_ONCE": 0})); look(s, "as the other starts")
    for op, pids in made.items():
        for p in pids:
            sid = sid_of(url, p); ed = lambda m: juno.post(s, f"/p/{p}/edit", {"payload": drawing(9, 90, **({"music": m} if m else {}))})
            if op == "edit_same": x = json.loads(juno.get(s, f"/api/skribls/{sid}?for=edit")[2])["skribl"]; x["thumbnail"] = CARD; x = {k: v for k, v in x.items() if k not in ("title", "caption", "metadataStripped")}; r = juno.post(s, f"/p/{p}/edit", {"payload": x})
            elif op == "edit_new": r = ed(tune(new)); want[p] = "new"
            elif op == "edit_none": r = ed(None); want[p] = None
            elif op == "edit_named": r = ed({"data": "/media/" + q(url, "select media_key from skribl_post_media m join skribl_posts p on p.id = m.post_id where p.public_id = %s", sid)[0][0], "name": "x", "trimStart": 0, "trimEnd": 2})
            elif op == "delete": r = juno.post(s, f"/p/{p}/delete", {}); want.pop(p)
            elif op == "studio": r = juno.post(s, f"/p/{p}/studio", {}); drafts.append(want.pop(p))
            elif op == "wrap": r = skribl(s, juno, {"wrap": None, "thumbnail": CARD}, "PUT", f"/api/skribls/{sid}/wrap")
            elif op == "answer": r = ben.post(s, "/posts", {"words": "", "draw_back": p, "payload": drawing(3, 30)}); want[r[1]["post"]] = want[p]
            elif op == "comment": r = ben.post(s, f"/p/{p}/comments", {"words": "s", "payload": drawing(3, 30, music=tune(R[want[p]]))})
            elif op == "again": x = json.loads(juno.get(s, f"/p/{p}/again")[2])["payload"]; x = {k: v for k, v in x.items() if k not in ("title", "caption", "metadataStripped")} | {"thumbnail": CARD}; r = juno.post(s, "/posts", {"words": "again", "payload": x}); want[r[1]["post"]] = want[p]
            elif op == "hide": r = skribl(s, juno, {"visibility": "private"}, "PATCH", f"/api/skribls/{sid}")
            else: continue
            if r[0] != 200: print("   REFUSED", op, r)
    look(s, "everything done there"); s.stop(); c = serve(CHANGE, url, 7303); look(c, "this one again (each played)"); print("  the button", boss.post(c, "/running/songs", {"after": 0})[1]); look(c, "and the button"); [juno.post(c, f"/p/{p}/delete", {}) for p in list(want)]; [w.post(c, f"/p/{p}/delete", {}) for p in list(want) for w in (ana, ben)]; print("  all taken back: songs left", q(url, "select count(*) from skribl_songs")[0][0]); c.stop(); dropdb(url)
