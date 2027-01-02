"""My own breaks of the changed lines: each in a copy of the tree, parts given per break, on one of two PostgreSQLs (one lane each). brk.py <lane port> <name>|<name>..."""
import os, re, shutil, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); B = os.path.dirname(HERE) + "/coldread4/"; M = HERE + "/mut/"
R, D, J, T = "skribl/room.py", "skribl/describing.py", "social/static/running.js", "social/running.py"
W1 = "waits = not _sweep() or commit is not None and _stuck(s, commit) or _whole(s) > began_at + 1_000_000"
W2 = "waits = waits or not _sweep() or _stuck(s, commit) or _whole(s) > began_at + 1_000_000"
BR = {
 # _near
 "near: the largest is not asked about": ([(R, "return empty * 12 < held or empty <= most", "return empty * 12 < held")], "15"),
 "near: twice the largest": ([(R, "return empty * 12 < held or empty <= most", "return empty * 12 < held or empty <= 2 * most")], "15,14"),
 "near: half the largest": ([(R, "return empty * 12 < held or empty <= most", "return empty * 12 < held or empty <= most // 2")], "15"),
 "near: a fifth, not a twelfth": ([(R, "return empty * 12 < held or", "return empty * 5 < held or")], "15,14"),
 "spare: the largest is the smallest": ([(R, "sa.func.coalesce(sa.func.max(size), 0))).one()", "sa.func.coalesce(sa.func.min(size), 0))).one()")], "15"),
 # STUCK and _stuck
 "STUCK 1": ([(R, "STUCK = 100", "STUCK = 1")], "15,14"),
 "STUCK 450": ([(R, "STUCK = 100", "STUCK = 450")], "15,14"),
 "STUCK 5000": ([(R, "STUCK = 100", "STUCK = 5000")], "15"),
 "stuck: asked once, not three times": ([(R, "    for again in range(3):\n        if again:", "    for again in range(1):\n        if again:")], "15,14"),
 "stuck: no rest between": ([(R, "            time.sleep(.5)\n", "")], "15,14"),
 "stuck: swept again only said": ([(R, "            if not _sweep():\n                return True\n        commit()", "        commit()")], "15,14"),
 "stuck: kept out as it sweeps again, and not told": ([(R, "            if not _sweep():\n                return True\n        commit()", "            _sweep()\n        commit()")], "15,14"),
 "stuck: no commit before the count is read": ([(R, "                return True\n        commit()\n        if int(", "                return True\n        if int(")], "15,14"),
 "stuck: the drawings' rows, not their pieces": ([(R, "pg_stat_get_dead_tuples(reltoastrelid)", "pg_stat_get_dead_tuples(oid)")], "15"),
 "stuck: asked forty times": ([(R, "    for again in range(3):\n        if again:", "    for again in range(40):\n        if again:")], "15,14"),
 "stuck: never said": ([(R, "            return False\n    return True\n", "            return False\n    return False\n")], "15"),
 "first: said of every asking but the first": ([(R, "enough, first = False, before is None", "enough, first = False, before is not None")], "15"),
 "before the first: stuck, and written all the same a little": ([(R, "            return dict(nothing, waits=True)", "            return dict(nothing, waits=False)")], "15,14"),
 "at the end: kept out, and not told": ([(R, W2, "_sweep(); waits = waits or _stuck(s, commit) or _whole(s) > began_at + 1_000_000")], "15,14"),
 "at the end: not swept, only asked": ([(R, W2, "waits = waits or _stuck(s, commit) or _whole(s) > began_at + 1_000_000")], "15,14"),
 "halfway: not swept, only asked": ([(R, W1, "waits = commit is not None and _stuck(s, commit) or _whole(s) > began_at + 1_000_000")], "15,14"),
 "page: the old words where somebody has signed out": ([(J, "open too long, or you have signed out.", "open too long.")], "14"),
 # give_room_back
 "first: nothing asked before the first": ([(R, "if not _sweep() or _stuck(s, commit):", "if not _sweep():")], "15,14"),
 "first: kept out before the first, and not told": ([(R, "if not _sweep() or _stuck(s, commit):", "if _sweep() and _stuck(s, commit):")], "15,14"),
 "first: never": ([(R, "enough, first = False, before is None", "enough, first = False, False")], "15"),
 "first: every asking": ([(R, "enough, first = False, before is None", "enough, first = False, True")], "15,14"),
 "first: and ever after (never let go of)": ([(R, "since, first, (empty, held, most) = 0, False, _spare(s)", "since, (empty, held, most) = 0, _spare(s)")], "15,14"),
 "first: four megabytes": ([(R, "(1_000_000 if first else", "(4_000_000 if first else")], "15"),
 "first: two megabytes": ([(R, "(1_000_000 if first else", "(2_000_000 if first else")], "15,14"),
 "first: a tenth of one": ([(R, "(1_000_000 if first else", "(100_000 if first else")], "15,14"),
 "halfway: stuck, and not asked": ([(R, W1, "waits = not _sweep() or _whole(s) > began_at + 1_000_000")], "15,14"),
 "halfway: grown, and not told": ([(R, W1, "waits = not _sweep() or commit is not None and _stuck(s, commit)")], "15,14"),
 "halfway: kept out, and not told": ([(R, W1, "_sweep(); waits = commit is not None and _stuck(s, commit) or _whole(s) > began_at + 1_000_000")], "15,14"),
 "at the end: stuck, and not asked": ([(R, W2, "waits = waits or not _sweep() or _whole(s) > began_at + 1_000_000")], "15,14"),
 "at the end: grown, and not told": ([(R, W2, "waits = waits or not _sweep() or _stuck(s, commit)")], "15,14"),
 "halfway: how near is asked of what was": ([(R, "since, first, (empty, held, most) = 0, False, _spare(s)", "since, first = 0, False")], "15,14"),
 # room_taken
 "to_give: all that is empty": ([(R, '0 if dialect != "postgresql" or _near(empty, held, most) else empty', '0 if dialect != "postgresql" else empty')], "15,14"),
 "to_give: on SQLite too": ([(R, '0 if dialect != "postgresql" or _near(empty, held, most) else empty', '0 if _near(empty, held, most) else empty')], "15,14"),
 "to_give: the largest of one kind alone": ([(R, "most = sum(int(n) for _, _, n, _, _ in rows), sum(int(b or 0) for *_, b, _ in rows), max((int(m or 0) for *_, m in rows), default=0)", "most = sum(int(n) for _, _, n, _, _ in rows), sum(int(b or 0) for *_, b, _ in rows), min((int(m or 0) for *_, m in rows), default=0)")], "15,14"),
 # running.py
 "spare: what is empty, not what can go": ([(T, 'of.get("empty", {}).get("to_give", 0)', 'of.get("empty", {}).get("bytes", 0)')], "14"),
 "spare: a half, not a quarter": ([(T, '.get("bytes", 0) // 4)', '.get("bytes", 0) // 2)')], "14"),
 # running.js
 "page: says it was in use, always": ([(J, "(j.waits ? 'The database had '", "(true ? 'The database had '")], "14"),
 "page: says that is as much, always": ([(J, "(j.waits ? 'The database had '", "(false ? 'The database had '")], "14"),
 "page: the room left, said of the songs": ([(J, "(left ? 'room ' : '')", "'room '")], "14"),
 "page: the room left, never said of the songs": ([(J, "(left ? 'room ' : '')", "''")], "14"),
 # describing.py
 "play: made each time it is named": ([(D, "        if key not in made:\n", "        if True:\n")], "16"),
 "play: the bytes held as the letters are made": ([(D, "            del raw\n", "")], "16"),
 "play: what was read held": ([(D, "            del got\n", "")], "16"),
 "play: the letters held": ([(D, "            del letters\n", "")], "16"),
 "play: one that is gone stops the rest": ([(D, "            if not got:\n                continue\n            raw, content_type = got\n            del got", "            if not got:\n                break\n            raw, content_type = got\n            del got")], "16,15,14"),
}
SKIP = shutil.ignore_patterns(".git", "node_modules", "__pycache__", "*.mp4", "*.webm")
def one(name, port):
    edits, parts = BR[name]; at = M + re.sub(r"\W+", "-", name)[:60]; shutil.rmtree(at, ignore_errors=True); shutil.copytree(B, at, ignore=SKIP, symlinks=True)
    for f, x, y in edits:
        t = open(f"{at}/{f}").read(); assert t.count(x) == 1, (name, t.count(x), x); open(f"{at}/{f}", "w").write(t.replace(x, y))
    out = []
    for p in parts.split(","):
        env = dict(os.environ, SONGSONCE_ONLY=p, PYTHONDONTWRITEBYTECODE="1", DATABASE_URL=f"postgresql+psycopg://postgres@127.0.0.1:{port}/postgres", PATH="/tmp/skribl-venv/bin:" + os.environ["PATH"]); t = time.time()
        try: r = subprocess.run(["/tmp/skribl-venv/bin/python3", "harness/verify_songsonce.py"], cwd=at, env=env, capture_output=True, text=True, timeout=300); o = r.stdout + r.stderr; rc = r.returncode
        except subprocess.TimeoutExpired as ex: o = (ex.stdout or b"").decode() if isinstance(ex.stdout, bytes) else (ex.stdout or ""); rc = "NEVER ENDED"
        bad = re.findall(r"^.*\[FAIL\].*$", o, re.M); last = (o.strip().splitlines() or ["nothing said"])[-1][:160]
        out.append(f"{p}: exit {rc} in {time.time() - t:.0f} s: " + ("RED: " + " | ".join(x.strip()[:230] for x in bad[:3]) if bad else ("GREEN " if rc == 0 else "?? ") + last))
        if bad or rc != 0: break
    shutil.rmtree(at, ignore_errors=True)
    return f"## {name}\n   " + "\n   ".join(out)
if __name__ == "__main__":
    for n, (e, _) in BR.items():
        for f, x, _y in e:
            c = open(B + f).read().count(x)
            if c != 1: print("NOT ONCE:", n, c); 
    port = sys.argv[1]; names = sys.argv[2].split("|") if len(sys.argv) > 2 and sys.argv[2] else []
    for n in names: print(one(n, port), flush=True)
