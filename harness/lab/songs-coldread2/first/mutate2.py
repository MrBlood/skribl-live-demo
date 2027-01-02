"""The change broken, one way at a time, in a copy of its own, and its suite run over it (PostgreSQL, the parts that could tell): which rows go red, or that none does. ONLY=<names> ; JOBS=3"""
import concurrent.futures as cf, pathlib, sys
from rig import *
S, R, M, J, A, T, RT = "skribl/storage.py", "skribl/room.py", "social/running.py", "social/static/running.js", "app.py", "social/templates/social/running.html", "skribl/routes.py"
BREAKS = {
 "its row taken against a play being counted": (S, [('with_for_update={"key_share": True})\n            if not _song_inside', 'with_for_update=True)\n            if not _song_inside')], "12"),
 "the card calls the drawings themselves empty": (R, [("- held * 16 / 15))", "- held * 0))")], "9,14"),
 "every table is written anew, people's too": (R, [("VACUUM (FULL) skribl_posts", "VACUUM (FULL)")], "13,14"),
 "the table is asked for for three seconds at a go": (R, [("'300ms'", "'3s'")], "14"),
 "the button moves one and stops, and says there is no more": (S, [("            more = True\n            break", "            break")], "13,14"),
 "a song moved by the button is not kept": (M, [("commit=site().session().commit)", "commit=site().session().rollback)")], "13,14"),
 "the room is given back with the drawings' indexes lost": (R, [('conn.execute(sa.text("VACUUM (FULL) skribl_posts"))', 'conn.execute(sa.text("VACUUM (FULL) skribl_posts")); conn.execute(sa.text("DROP INDEX IF EXISTS ix_skribl_posts_replaced_by"))')], "14"),
 "what the other half of a broken move wrote stays": (S, [("        with s.begin_nested():\n            if patient is not None:\n                s.execute(_sa.text(\"SELECT set_config('lock_timeout', '50ms', true)\"))", "        import contextlib as _c\n        with _c.nullcontext():\n            if patient is not None:\n                s.execute(_sa.text(\"SELECT set_config('lock_timeout', '50ms', true)\"))")], "11,12"),
 "stopped, the button starts from the beginning, for ever": (J, [("after = j.after; moved += j.moved;", "moved += j.moved;")], "14"),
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
