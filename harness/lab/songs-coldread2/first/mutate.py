"""The change broken, one way at a time, in a copy of its own, and its suite run over it (PostgreSQL, the parts that could tell): which rows go red, or that none does. ONLY=<names> ; JOBS=3"""
import concurrent.futures as cf, pathlib, sys
from rig import *
S, R, M, J, A, T, RT = "skribl/storage.py", "skribl/room.py", "social/running.py", "social/static/running.js", "app.py", "social/templates/social/running.html", "skribl/routes.py"
BREAKS = {
 "not read again with the row in hand": (S, [('            s.refresh(post, ["payload_json"], with_for_update={"key_share": True})\n', "")], "11,12"),
 "its details not taken out": (S, [("whole = post.payload_json if post.payload_json.get(STRIPPED) else dict(strip_payload(post.payload_json), **{STRIPPED: True})", "whole = post.payload_json")], "11"),
 "its patience not given back": (S, [("""        if patient is not None and s.is_active:
            s.execute(_sa.text("SELECT set_config('lock_timeout', :was, true)"), {"was": patient})""", "        pass")], "12"),
 "it waits as long as it takes": (S, [("'50ms'", "'0'")], "12"),
 "what cannot be read is not caught": (S, [("InvalidRequestError, ValueError, TypeError, KeyError)", "InvalidRequestError)")], "11"),
 "a kind that can't be read back is moved": (S, [(" and content_type in _EXT and songs_ready()", " and songs_ready()")], "11"),
 "a drawing with one of its songs moved already": (S, [("for k in keys if k not in had]", "for k in keys]")], "11,12,13"),
 "the button keeps every drawing it has read": (S, [("            s.expunge(post)      # (its drawing and its song are megabytes, and the next one's are too)\n", "")], "11,12,13,14"),
 "refused, the room is said to be given back": (R, [("""                            return False
""", """                            return True
""")], "13,14"),
 "whatever goes wrong, the room is said to be given back": (R, [("""    except (sa.exc.DBAPIError, sqlite3.Error):
        return False""", """    except (sa.exc.DBAPIError, sqlite3.Error):
        return True""")], "13,14"),
 "the room is never given back, and said to be": (R, [('conn.execute(sa.text("VACUUM (FULL) skribl_posts"))', "pass"), ('conn.execute("VACUUM")', "pass")], "13,14"),
 "the connection that gave it back goes on being impatient": (R, [('conn.execute(sa.text("RESET lock_timeout"))', "pass")], "13,14"),
 "the switch is off unless it is asked for": (A, [('os.environ.get("SKRIBL_SONGS_ONCE", "1") == "1"', 'os.environ.get("SKRIBL_SONGS_ONCE", "0") == "1"')], ""),
 "anybody signed in may press it": (M, [("""            return _json_error("stale", 403)
        _admin()
        body""", """            return _json_error("stale", 403)
        body""")], "14"),
 "no token is asked for": (M, [("""        if not origin_ok() or not token_ok():
            return _json_error("stale", 403)
        _admin()
        body""", """        _admin()
        body""")], "14"),
 "the button goes round and round on what it can't move": (S, [("        after = i\n", "        after = i if post is None or 'music' not in str(type(post)) else after\n")], "13"),
 "a play of one that can't be moved is a 500 (any other fault)": (S, [("            had = set(", "            assert not any('odd' in str(f.get('music'))[:0] for f in ())\n            had = set(")], "11"),
 "a play moves it before the answer is made": (RT, [("        put_away(post)\n        return resp", "        return resp"), ("        payload = dict(post.payload_json or {})\n        # ...its song", "        put_away(post)\n        payload = dict(post.payload_json or {})\n        # ...its song")], "11,12"),
 "the card's empty is never said": (R, [("    of[\"empty\"] = empty\n", "    of[\"empty\"] = 0\n")], "9,14"),
 "the line says nothing once a press has failed": (J, [("""      .catch(function () { rest('It stopped with ' + many(moved) + ' moved', 'What was moved stays moved. Nothing is lost.', 'Go on'); });""", """      .catch(function () { });""")], "14"),
 "the room is given back before the songs are moved": (J, [("        if (moved || !left) tidy();", "        if (!left) tidy();")], "14"),
 "the songs of drawings that are hidden, or taken down, are left": (S, [("    return (_sa.select(SkriblPost.id).where(SkriblPost.has_audio.is_(True),", "    return (_sa.select(SkriblPost.id).where(SkriblPost.has_audio.is_(True), SkriblPost.visibility == 'unlisted',")], "13,14"),
 "an earlier version that is kept is never moved": (S, [("    return (_sa.select(SkriblPost.id).where(SkriblPost.has_audio.is_(True),", "    return (_sa.select(SkriblPost.id).where(SkriblPost.has_audio.is_(True), SkriblPost.replaced_by.is_(None),")], "13,14"),
 "a drawing's photo is moved out with its song": (A, [('takes=("audio/",) if', 'takes=("audio/", "image/") if')], ""),
 "only the first page's song is moved": (S, [("            stored, keys = externalise_payload(whole, store, _iter_media_items)\n", "            stored, keys = externalise_payload(whole, store, lambda p: list(_iter_media_items(p))[:1])\n")], "11,12,13"),
 "a song is moved, and who holds it not written down": (S, [("            s.add_all([SkriblPostMedia(post_id=post.id, media_key=k) for k in keys if k not in had])\n", "")], "11"),
}
only = [x for x in os.environ.get("ONLY", "").split("|") if x]
def one(name):
    f, subs, parts = BREAKS[name]; d = pathlib.Path(WORK) / "trees" / ("m_" + re.sub(r"\W+", "_", name)[:40]); subprocess.run(["rm", "-rf", str(d)]); d.mkdir(parents=True)
    subprocess.run(f"cd {CHANGE} && git archive HEAD | tar -x -C {d}", shell=True, check=True); p = d / f; s = p.read_text()
    for a, b in subs: assert a in s, (name, a[:60]); s = s.replace(a, b, 1)
    p.write_text(s); e = dict(os.environ, DATABASE_URL=PG + "/postgres", PYTHONDONTWRITEBYTECODE="1")
    if parts: e["SONGSONCE_ONLY"] = parts
    r = subprocess.run([PY, "harness/verify_songsonce.py"], cwd=d, env=e, capture_output=True, text=True, timeout=400); subprocess.run(["rm", "-rf", str(d)])
    red = [l.strip()[7:150] for l in r.stdout.splitlines() if "[FAIL]" in l]; end = [l for l in r.stdout.splitlines() if "passed" in l][-1:] or [r.stderr[-300:]]
    return name, parts or "all", end[0].split(" FAIL")[0], red
with cf.ThreadPoolExecutor(int(os.environ.get("JOBS", 3))) as ex:
    for name, parts, end, red in ex.map(one, [n for n in BREAKS if not only or n in only]): print(("RED   " if red else "GREEN ") + f"{name} (parts {parts}: {end.strip()})"); [print("        ", x) for x in red]; sys.stdout.flush()
