"""breaks.py atonce|songs TREE [NAME...] -- each break made in a copy of TREE of its own, and the parts of the suite that should see it run there: RED IS RIGHT.

PG=postgresql://postgres@127.0.0.1:5433/postgres (README.md says how one is made), PY=the venv's python3, AT_ONCE=3, WORK=where the copies go (/tmp/two-at-once).
One that says NOT MADE no longer fits the code: the line it changes has been written again, and so must the break be."""
import concurrent.futures as cf
import os
import pathlib
import shutil
import subprocess
import sys

which, tree, asked = sys.argv[1], pathlib.Path(sys.argv[2]).resolve(), sys.argv[3:]
B = __import__({"atonce": "breaks_atonce", "songs": "breaks_songs"}[which]).B
SUITE, VAR = {"atonce": ("verify_atonce.py", "ATONCE"), "songs": ("verify_songsonce.py", "SONGSONCE")}[which]
WORK, PG, PY = pathlib.Path(os.environ.get("WORK", "/tmp/two-at-once")), os.environ.get("PG", "postgresql://postgres@127.0.0.1:5433/postgres"), os.environ.get("PY", "/tmp/skribl-venv/bin/python3")


def run(name):
    file, subs, parts, *of = B[name]
    at = WORK / f"{which}-{name}"
    shutil.rmtree(at, ignore_errors=True)
    shutil.copytree(tree, at, ignore=shutil.ignore_patterns(".git", "__pycache__", "node_modules"), symlinks=True)
    try:
        s = (at / file).read_text()
        for a, b in subs:
            if s.count(a) != 1:
                return f"NOT MADE {name} ({s.count(a)} places): {a[:70]!r}"
            s = s.replace(a, b)
        (at / file).write_text(s)
        env = dict(os.environ, DATABASE_URL=PG, **{VAR + "_ONLY": parts}, **({VAR + "_OF": of[0]} if of else {}))
        r = subprocess.run([PY, "harness/" + SUITE], cwd=at, env=env, capture_output=True, text=True, timeout=300)
    finally:
        shutil.rmtree(at, ignore_errors=True)
    fails = [x.strip()[:330] for x in r.stdout.splitlines() if "[FAIL]" in x]
    return f"{'red  ' if fails else 'GREEN'} {name}: " + (" || ".join(fails)[:520] if fails else (r.stdout.strip().splitlines() or [r.stderr[-200:]])[-1])


with cf.ThreadPoolExecutor(int(os.environ.get("AT_ONCE", "3"))) as ex:
    for out in ex.map(run, asked or list(B)):
        print(out, flush=True)
