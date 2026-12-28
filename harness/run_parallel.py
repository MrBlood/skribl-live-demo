"""Run named suites side by side, each against a fresh server of its own.

FOR THE LOOP BETWEEN AN EDIT AND A PULL REQUEST, NOT FOR THE RECORD. The suites
a change touches used to run one after another against the one server on 5001
that most of them assumed, and on a day of small fixes that was half of every
change's time (owner: "1 change is 40 minutes? We have an efficiency
problem"). Every suite reads SKRIBL_BASE now, so several can run at once, each
against its own server and its own database.

A RED FROM A SUITE THAT MEASURES IS RE-RUN ALONE BEFORE IT COUNTS.
release_run.py's BATCHES tags each suite that MEASURES (painted pixels,
geometry, frame pacing) or touches a STORE a neighbour could see; a second
Chromium competing for the CPU reads as a moved pixel or a late frame there,
which is why the seal runs them alone. Most of the heavy suites carry that
tag, so running them one at a time here would save almost nothing. Load
makes those checks fail, not pass, so they run side by side with the rest,
and any of them that comes back red runs again alone, nothing beside it. A red
from an untagged suite is reported as it is: a re-run is only for contention,
never to wash out a flake. The tag is the one place the decision lives, and
this reads it rather than keeping a second list. Main's full run after every
merge still runs them as the seal does.

THE FIRST RED IS KEPT, AND A GREEN ALONE DOES NOT ERASE IT (the outside
reviewer of v325, QA-001). The alone answer used to replace the red one: the
summary read 19/19 and the exit was 0, and the red run's log was overwritten
by the re-run, so the red that found a real defect survived only because
someone copied it off the terminal. Now the red run keeps its log, the re-run
writes its own (<suite>.alone.log), and a suite that went red beside others
and green alone is INTERMITTENT: both counts on its line, listed apart, never
counted as ok, and the exit is 3 (1 when anything simply failed), so a script
or a summary cannot read it as a clean pass. Whether an intermittent red was
load or a defect is a judgement the person quoting it has to make, in words.
No release gate uses this runner. CI (run_harness.sh) runs each suite once
and reports what it said; the seal (release_run.py) runs a red once more,
alone, before it counts (again_alone(), the owner's rule of Dec 7), and
names every suite that needed it.

WHAT IT DOES NOT DO. It does not write harness/LAST-RUN.txt, stamp the docs
or stand in for a seal, which is still release_run.py. Its result lines are
the runner's own ("verify_x.py: ok -- 12/12 passed"), with each failing
suite's [FAIL] lines said again at the end, so a pull request can quote them.

    python3 harness/run_parallel.py -j 3 verify_parity.py verify_onepill.py ...

Servers come from harness/bootstrap.sh on ports from 5101 up (the suites that
host their own servers use fixed ports below that, or a free one), and are
stopped at the end. Servers and suites run on one venv, SKRIBL_VENV or
bootstrap's own default, so a bare `python3` can start this.
"""
import argparse
import os
import re
import socket
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HARNESS = ROOT / "harness"
VENV = os.environ.get("SKRIBL_VENV", "/tmp/skribl-venv")
# The suites' interpreter is the servers' one, which bootstrap.sh makes if it
# is missing. sys.executable was whatever started this file: a system python3
# without playwright, and every suite died on its first import.
PY = str(Path(VENV) / "bin" / "python3")
LOGS = Path(os.environ.get("RUN_PARALLEL_LOGS", "/tmp/run_parallel"))


def alone_suites():
    """The suites release_run.py runs alone because they measure or share a store.

    Read from its BATCHES, where each solo batch carries its reason as a tag
    in a trailing comment. Only those two reasons are about neighbours; a solo
    batch for size, or one marked unrecorded, may share a lane here.
    """
    alone = set()
    for line in (HARNESS / "release_run.py").read_text(encoding="utf-8").splitlines():
        m = re.match(r'\s*\[\s*"(verify_\w+\.py)"\s*\],\s*#\s*([a-z ,]+)', line)
        if m and {"measures", "store"} & set(re.split(r"[ ,]+", m.group(2).strip())):
            alone.add(m.group(1))
    return alone


def free(port):
    with socket.socket() as s:
        return s.connect_ex(("127.0.0.1", port)) != 0


def boot(port):
    """One fresh server on PORT, as (port, its database), or None with the reason printed.

    THE DATABASE TRAVELS WITH THE ADDRESS. Several suites also open the
    database in-process (a Flask test client, a direct query) through
    DATABASE_URL, which run_harness.sh exports for them; given only the
    server's address they opened an empty default and failed on "no such
    table" (verify_delivery, verify_deletion_foundation, in this tool's first
    full run)."""
    out = subprocess.run([str(HARNESS / "bootstrap.sh"), VENV, str(port)], cwd=ROOT,
                         capture_output=True, text=True, timeout=600)
    db = re.search(r"db:\s*(\S+\.db)", out.stdout)
    if out.returncode != 0 or f"127.0.0.1:{port}" not in out.stdout or not db:
        print(f"  server on {port} did not start:\n{out.stdout[-600:]}{out.stderr[-600:]}")
        return None
    return port, db.group(1)


def stop(port):
    subprocess.run(["fuser", "-k", f"{port}/tcp"], capture_output=True)


def log_path(suite, tag=""):
    """verify_x.log for a suite's run, verify_x.alone.log for its re-run alone:
    the re-run never writes over the run it re-runs."""
    return LOGS / (suite[:-3] + ("." + tag if tag else "") + ".log")


def run(suite, server, timeout, tag=""):
    port, db = server
    LOGS.mkdir(parents=True, exist_ok=True)
    log = log_path(suite, tag)
    # What run_harness.sh gives a suite: its server, that server's database,
    # and the posting limit the harness raises (bootstrap raised it for the
    # server; a suite that posts in-process needs it too).
    env = dict(os.environ, SKRIBL_BASE=f"http://127.0.0.1:{port}",
               DATABASE_URL=f"sqlite:///{db}",
               SKRIBL_RATE_MAX_POSTS=os.environ.get("SKRIBL_RATE_MAX_POSTS", "100000"))
    # A suite that reads SKRIBL_BASE with NO default treats "unset" as "bring
    # your own server" (verify_deletion_foundation needs the local media
    # store, which the shared server does not use), so it gets none, as under
    # run_harness.sh. Read off the call itself, not a list of names.
    if re.search(r"""os\.environ\.get\(\s*["']SKRIBL_BASE["']\s*\)""",
                 (HARNESS / suite).read_text(encoding="utf-8", errors="replace")):
        env.pop("SKRIBL_BASE")
    t0 = time.monotonic()
    with open(log, "w", encoding="utf-8") as fh:
        try:
            code = subprocess.run([PY, str(HARNESS / suite)], cwd=ROOT, env=env,
                                  stdout=fh, stderr=subprocess.STDOUT, timeout=timeout).returncode
        except subprocess.TimeoutExpired:
            code = "timeout"
    text = log.read_text(encoding="utf-8", errors="replace")
    counts = re.findall(r"^\s*(\d+)/(\d+) passed", text, re.M)
    fails = [l.strip()[:300] for l in text.splitlines() if re.match(r"\s*\[FAIL\]", l)][:8]
    skip = re.search(r"^SUITE-SKIPPED:\s*(.*)$", text, re.M)
    return {"suite": suite, "code": code, "counts": counts[-1] if counts else None,
            "fails": fails or ([] if code == 0 else text.splitlines()[-6:]),
            "skip": skip.group(1).strip() if skip else None,
            "secs": time.monotonic() - t0, "log": str(log)}


def verdict(r):
    """ok, skip, fail or intermittent. Exit 77 is a suite declining to run for a
    missing prerequisite (verify_mp4 without real Chrome): run_harness.sh
    reports it as SKIPPED, apart from the passes and not as a failure, and so
    does this. A re-run alone (it carries the red run as "first") that passed
    is intermittent; one that failed again is a failure. AND ONE THAT PRINTED A
    RED ROW AND SAID IT PASSED IS RED (Dec 27: verify_bloobpost read the wrong
    field of its rows, so it ended "49/49 passed" whatever it had printed)."""
    if r["code"] == 77:
        return "skip"
    ok = r["code"] == 0 and r["counts"] and r["counts"][0] == r["counts"][1] and not r["fails"]
    if ok and r.get("first"):
        return "intermittent"
    return "ok" if ok else "fail"


def got(r):
    return f"{r['counts'][0]}/{r['counts'][1]}" if r["counts"] else "no summary"


def line(r):
    v = verdict(r)
    if v == "skip":
        return f"  {r['suite']}: SKIPPED (0 assertions) -- {r['skip'] or 'no reason given'}"
    if r.get("first"):
        f = r["first"]
        state = "INTERMITTENT" if v == "intermittent" else f"FAIL -- exit {r['code']}"
        return (f"  {r['suite']}: {state} -- {got(f)} passed beside others, {got(r)} alone "
                f"({f['secs'] / 60:.1f} + {r['secs'] / 60:.1f} min)")
    state = "ok" if v == "ok" else f"FAIL -- exit {r['code']}"
    wrong = ", and it printed a red row: its own count is wrong" if v == "fail" and r["code"] == 0 and r["fails"] else ""
    return f"  {r['suite']}: {state} -- {got(r)} passed ({r['secs'] / 60:.1f} min){wrong}"


def ci_budget(suite, text=None):
    """The seconds run_harness.sh gives a suite before it stops it (CI's limit,
    and the seal's): 600, or the suite's own line there."""
    text = (HARNESS / "run_harness.sh").read_text() if text is None else text
    own = re.search(r'\[ "\$suite" = "' + re.escape(suite) + r'" \] && budget=(\d+)', text)
    return int(own.group(1)) if own else int(re.search(r"^\s*budget=(\d+)\s*$", text, re.M).group(1))


def near_budget(results, budget=ci_budget, share=0.8):
    """THIS RUNNER STOPS NO SUITE AT CI'S LIMIT, SO IT SAYS WHEN ONE IS NEAR IT
    (Dec 23, main red after #1485: verify_keepdrawing gained twenty-six rows,
    took eleven minutes here beside others, and was cut off at its ten on CI in
    both lanes, every row it had read green; nothing here had said a word).
    A line for each suite whose run here took over four fifths of its budget
    there: the one alone where it ran twice. Seconds here are this box's, and
    beside others they run long, so it is a word to look, never a failure."""
    out = []
    for r in results:
        if verdict(r) == "skip":
            continue
        limit = budget(r["suite"])
        if r["secs"] > share * limit:
            out.append(f"  !! {r['suite']} took {r['secs']:.0f} s here; run_harness.sh stops it at {limit} s on CI. "
                       "Time it alone, then split it (a second file through runpy, as verify_socialposts2.py) "
                       "or raise its budget once, before the push.")
    return out


def rerun_alone(results, alone, again):
    """Each tagged suite that failed runs again, alone, through again(suite);
    the red run rides along on the new result as "first", never discarded."""
    for i, r in enumerate(results):
        if r["suite"] in alone and verdict(r) == "fail":
            nxt = again(r["suite"])
            nxt["first"] = r
            print(line(nxt), flush=True)
            results[i] = nxt
    return results


def report(results, minutes):
    """The summary and the exit code: 0 all ok (skips said apart), 1 if any
    suite failed, 3 if none failed but one or more was intermittent."""
    bad = [r for r in results if verdict(r) == "fail"]
    flaky = [r for r in results if verdict(r) == "intermittent"]
    skipped = [r for r in results if verdict(r) == "skip"]
    ok = len(results) - len(bad) - len(flaky) - len(skipped)
    out = [f"\n{ok}/{len(results)} suites ok in {minutes:.1f} min (logs in {LOGS})"]
    if flaky:
        out.append(f"{len(flaky)} INTERMITTENT, red beside others and green alone, so NOT counted as ok "
                   "(quote both counts, and say whether the red was load or a defect): "
                   + ", ".join(r["suite"] for r in flaky))
    if skipped:
        out.append(f"{len(skipped)} skipped, so their coverage is NOT shown by this run: "
                   + ", ".join(r["suite"] for r in skipped))
    near = near_budget(results)
    if near:
        out.append("\nNEAR CI'S LIMIT FOR A SUITE (this runner stops none there):")
        out.extend(near)
    if bad or flaky:
        out.append("\n================ WHAT FAILED ================")
        for r in bad:
            for f in r["fails"]:
                out.append(f"{r['suite']} | {f}")
        for r in flaky:
            for f in r["first"]["fails"]:
                out.append(f"{r['suite']} | beside others, green alone | {f}")
    return "\n".join(out), (1 if bad else 3 if flaky else 0)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("-j", type=int, default=3, help="servers, and suites at once (default 3)")
    ap.add_argument("--timeout", type=int, default=3000, help="seconds per suite")
    ap.add_argument("suites", nargs="+")
    a = ap.parse_args()
    suites = [s if s.endswith(".py") else s + ".py" for s in a.suites]
    missing = [s for s in suites if not (HARNESS / s).is_file()]
    if missing:
        sys.exit("no such suite: " + ", ".join(missing))
    alone = alone_suites()
    # CI'S FACES, as run_harness.sh and the seal draw in (release_run.ci_faces():
    # this box's image prefers Inter, which CI has not, and a row about words
    # fitting green here in Inter was red on main twice, after #1036 and
    # #1047). Every suite started below, and its browser, inherits the setting.
    sys.path.insert(0, str(HARNESS))
    import release_run
    faces, faces_problem = release_run.ci_faces()
    print(f"faces: {faces}" + (f" -- {faces_problem}" if faces_problem else ""), flush=True)
    n = max(1, min(a.j, len(suites)))

    ports, p = [], 5101
    while len(ports) < n:
        if free(p):
            ports.append(p)
        p += 1
    with ThreadPoolExecutor(n) as ex:
        up = [x for x in ex.map(boot, ports) if x]
    if not up:
        sys.exit("no server started")
    print(f"{len(up)} server(s) on {', '.join(str(s[0]) for s in up)}; {len(suites)} suite(s), "
          f"{sum(s in alone for s in suites)} of them re-run alone if red")

    results, lock = [], threading.Lock()
    queue = list(suites)

    def worker(server):
        while True:
            with lock:
                if not queue:
                    return
                suite = queue.pop(0)
            r = run(suite, server, a.timeout)
            with lock:
                results.append(r)
                print(line(r), flush=True)

    t0 = time.monotonic()
    try:
        threads = [threading.Thread(target=worker, args=(server,)) for server in up]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        # Every other suite has finished: nothing runs beside these.
        rerun_alone(results, alone, lambda s: run(s, up[0], a.timeout, tag="alone"))
    finally:
        for port, _db in up:
            stop(port)

    text, code = report(results, (time.monotonic() - t0) / 60)
    print(text)
    sys.exit(code)


if __name__ == "__main__":
    main()
