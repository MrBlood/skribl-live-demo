"""This reader's own breaks: each one line, in a copy of the tree of its own; and what harness/verify_songsonce.py says of it on PostgreSQL (and, where asked, on SQLite). breaks.py <names,...|all> [-j N]"""
import concurrent.futures as cf, os, re, shutil, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); B = os.path.dirname(HERE) + "/coldread/"; M = HERE + "/mut/"
R, S, J, T = "skribl/room.py", "skribl/storage.py", "social/static/running.js", "social/running.py"
BR = {
 "control": [],
 # the newest lines: one in somebody's hands is come back to
 "come back to at once, with no rest between": [(R, "            time.sleep(.05)\n", "")],
 "come back to once, not eight times": [(R, "for _ in range(8):", "for _ in range(1):")],
 "come back to before what was let go of is room": [(R, "        if passed and not waits:", "        if False:")],
 "the ones it got are kept in the list, the ones it did not are dropped": [(R, "passed = [i for i in passed if not again(i)]", "passed = [i for i in passed if again(i)]")],
 "kept out halfway, and not told": [(R, "_spare(s), not done or _whole(s) > began_at + 1_000_000", "_spare(s), _whole(s) > began_at + 1_000_000")],
 "kept out at the very end, and not told": [(R, "        waits = waits or not _sweep() or _whole(s) > began_at + 1_000_000", "        _sweep()\n        waits = waits or _whole(s) > began_at + 1_000_000")],
 "no sweep at the very end": [(R, "        waits = waits or not _sweep() or _whole(s) > began_at + 1_000_000", "        waits = waits or _whole(s) > began_at + 1_000_000")],
 "grown at the very end, and not told": [(R, "        waits = waits or not _sweep() or _whole(s) > began_at + 1_000_000", "        waits = waits or not _sweep()")],
 "grown halfway, and not told": [(R, "_spare(s), not done or _whole(s) > began_at + 1_000_000", "_spare(s), not done")],
 "near enough at a quarter": [(R, "return empty * 12 < held", "return empty * 4 < held")],
 "near enough at a hundredth": [(R, "return empty * 12 < held", "return empty * 100 < held")],
 "how much is empty is not asked again": [(R, "since, (empty, held), waits = 0, _spare(s), not done", "since, waits = 0, not done")],
 "what was passed by is not put down": [(R, "        if not again(i):\n            passed.append(i)\n", "        again(i)\n")],
 "a go that only wrote a little is asked from the wrong place": [(R, "written, before, since = written + 1, i, since + (size or 0)", "written, before, since = written + 1, i - 1, since + (size or 0)")],
 # the page
 "how many were written, of the last asking alone": [(J, "wrote += j.written;", "wrote = j.written;")],
 "how many were written, never added": [(J, "toGo = j.left; wrote += j.written;", "toGo = j.left;")],
 "asked for ever while there is some": [(J, "if (j.still && !j.waits && ++goes < 3)", "if (j.still && !j.waits)")],
 "asked again though it waits": [(J, "if (j.still && !j.waits && ++goes < 3)", "if (j.still && ++goes < 3)")],
 "asked only once": [(J, "if (j.still && !j.waits && ++goes < 3)", "if (false)")],
 "says given back, whether or not any was (one stayed)": [(J, "(wrote ? ', and the room they left is given back.' : '.')", "', and the room they left is given back.'")],
 "what stayed is still waited for before it is said": [(J, "goes = 0;\n      return again().then", "return again().then")],
 # the table asked after
 "asked at every play whether the table is there": [(S, "                _songs_ready[engine] = hit\n", "                pass\n")],
 "told five minutes instead of five seconds": [(R, "SET lock_timeout = '5s'", "SET lock_timeout = '8s'")],
}
SKIP = shutil.ignore_patterns(".git", "node_modules", "__pycache__", "*.mp4", "*.webm")
def one(name):
    at = M + re.sub(r"\W+", "-", name)[:50]; shutil.rmtree(at, ignore_errors=True); shutil.copytree(B, at, ignore=SKIP, symlinks=True)
    for f, x, y in BR[name]:
        t = open(f"{at}/{f}").read(); assert t.count(x) == 1, (name, t.count(x), x); open(f"{at}/{f}", "w").write(t.replace(x, y))
    out = []
    for parts, db in ((os.environ.get("PARTS", "14,15"), os.environ.get("SUITE_PG", "postgresql://postgres@127.0.0.1:5533/postgres")),) + ((("14,15", ""),) if os.environ.get("LITE") else ()):
        env = dict(os.environ, SONGSONCE_ONLY=parts, PYTHONDONTWRITEBYTECODE="1", PATH="/tmp/skribl-venv/bin:" + os.environ["PATH"]); env.pop("DATABASE_URL", None); db and env.update(DATABASE_URL=db); t = time.time()
        try: r = subprocess.run(["/tmp/skribl-venv/bin/python3", "harness/verify_songsonce.py"], cwd=at, env=env, capture_output=True, text=True, timeout=240); o = r.stdout + r.stderr; rc = r.returncode
        except subprocess.TimeoutExpired as ex: o = (ex.stdout or b"").decode() if isinstance(ex.stdout, bytes) else (ex.stdout or ""); rc = "NEVER ENDED"
        bad = re.findall(r"^.*\[FAIL\].*$", o, re.M); last = (o.strip().splitlines() or ["nothing said"])[-1][:140]
        out.append(f"{'pg' if db else 'sqlite'} {parts}: exit {rc} in {time.time() - t:.0f} s: " + ("RED: " + " | ".join(x.strip()[7:200] for x in bad[:3]) if bad else ("GREEN, nothing noticed: " if rc == 0 else "") + last))
    shutil.rmtree(at, ignore_errors=True)
    return f"## {name}\n   " + "\n   ".join(out)
if __name__ == "__main__":
    names = list(BR) if sys.argv[1] == "all" else sys.argv[1].split("|"); J_ = int(sys.argv[sys.argv.index("-j") + 1]) if "-j" in sys.argv else 1
    for n in names:
        for f, x, _ in BR[n]: assert open(B + f).read().count(x) == 1, (n, x)
    with cf.ThreadPoolExecutor(J_) as ex:
        for r in ex.map(one, names): print(r, flush=True)
