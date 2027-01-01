"""PostgreSQL multi-process concurrency for the shared-store rate limiter.

Everything else in this harness runs against SQLite and, for the limiter, threads
against a single dev server. That cannot answer the question a reviewer actually
asked: does insert-then-count hold when SEPARATE OS PROCESSES with SEPARATE
connections race for the last slots on the production database engine?

This suite answers it empirically: gunicorn with four worker processes, a real
PostgreSQL, a fresh identity with an empty bucket, quota 2, and twelve requests
released simultaneously through a threading.Barrier. Row counts are read straight
out of PostgreSQL rather than inferred from HTTP status codes.

SKIP SEMANTICS — read this before quoting a number from it.
    Without PostgreSQL, or without SKRIBL_PG_DSN, this suite exits 77 and reports
    SUITE-SKIPPED. run_harness.sh records skipped suites SEPARATELY: they
    contribute ZERO assertions to the aggregate and are listed by name. A skipped
    run of this file is NOT evidence that concurrency was tested. It is evidence
    that it was not.

SCOPE OF THE CONCLUSION — deliberately narrow.
    A pass closes multi-process over-admission for the TESTED configuration only:
    this PostgreSQL version, default isolation, gunicorn's default worker model,
    this connection setup, no induced failures, and a 12-request burst. It does
    not establish behaviour under every isolation level, pooling arrangement,
    failure mode, or production load.
"""
import json
import os
import shutil
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from pathlib import Path
from assertions import make_check

ROOT = Path(__file__).resolve().parent.parent
SKIP_EXIT = 77

WORKERS = 4
CONCURRENT = 12
QUOTA = 2
PORT = 5055


def skip(reason):
    print(f"SUITE-SKIPPED: {reason}")
    print("No assertions were executed. This is NOT evidence that PostgreSQL "
          "concurrency was tested.")
    raise SystemExit(SKIP_EXIT)


# --- availability gate -------------------------------------------------------
DSN = os.environ.get("SKRIBL_PG_DSN", "postgresql://skribl:skribl@127.0.0.1:5432/skribl")
if not shutil.which("psql") and not os.environ.get("SKRIBL_PG_DSN"):
    skip("no PostgreSQL client found and SKRIBL_PG_DSN is not set")
try:
    import psycopg
except ImportError:
    skip("the psycopg driver is not installed")
if not shutil.which("gunicorn"):
    skip("gunicorn is not installed")
try:
    with psycopg.connect(DSN, connect_timeout=5) as _c:
        PG_VERSION = _c.execute("show server_version").fetchone()[0]
except Exception as exc:
    skip(f"cannot connect to PostgreSQL at the configured DSN ({type(exc).__name__})")

results = []
check = make_check(results)


def version(pkg):
    try:
        from importlib.metadata import version as _v
        return _v(pkg)
    except Exception:
        return "unknown"


SA_DSN = DSN.replace("postgresql://", "postgresql+psycopg://", 1)
KEY = "pgrace-" + uuid.uuid4().hex[:12]          # fresh identity => empty bucket

print("\nENVIRONMENT — recorded so the result can be interpreted")
for label, value in (("PostgreSQL", PG_VERSION),
                     ("gunicorn", version("gunicorn")),
                     ("Python", sys.version.split()[0]),
                     ("Flask", version("flask")),
                     ("SQLAlchemy", version("sqlalchemy")),
                     ("psycopg", version("psycopg"))):
    print(f"  {label:<12}: {value}")
print(f"  {'workers':<12}: {WORKERS} gunicorn processes")
print(f"  {'burst':<12}: {CONCURRENT} simultaneous requests, quota {QUOTA}")

# --- schema ------------------------------------------------------------------
env = dict(os.environ,
           DATABASE_URL=SA_DSN,
           SKRIBL_RATE_BACKEND="db",
           SKRIBL_RATE_HMAC_KEY=KEY,
           SKRIBL_RATE_MAX_POSTS=str(QUOTA),
           SKRIBL_RATE_MAX_ATTEMPTS="500",
           SECRET_KEY="pgtest")
# Migrate, do not create_all(). This suite reuses a long-lived database, and
# create_all() only ever CREATES — it cannot add a column to a table that already
# exists. When `visibility` landed in v132 this suite started returning 500s on
# every insert against its stale table, which is the exact failure mode the
# Alembic chain exists to prevent. Running the real chain here also means every
# PostgreSQL run dogfoods it.
init = subprocess.run([sys.executable, "-m", "alembic", "upgrade", "head"],
                      cwd=str(ROOT), env=env, capture_output=True, text=True)
if init.returncode != 0:
    # A database created before the chain existed has the tables but no
    # alembic_version; stamp the baseline, then upgrade.
    subprocess.run([sys.executable, "-m", "alembic", "stamp", "6aa1de24dda3"],
                   cwd=str(ROOT), env=env, capture_output=True, text=True)
    init = subprocess.run([sys.executable, "-m", "alembic", "upgrade", "head"],
                          cwd=str(ROOT), env=env, capture_output=True, text=True)
if init.returncode != 0:
    skip(f"could not migrate the schema on PostgreSQL: {init.stderr.strip()[:160]}")

# Baselines. The table is shared with any earlier run, so every assertion below
# measures a DELTA rather than an absolute count — an absolute count silently
# folds in unrelated rows and turns a passing system into a failing assertion
# (or, worse, the reverse).
# Rate events are counted BY THIS RUN'S IDENTITY, not as a whole-table delta.
# The opportunistic cleanup sweep deletes expired rows during the burst, so a
# table-wide delta can legitimately go negative and fail a healthy system — it
# did exactly that once. KEY is fresh per run, so these rows are unambiguously
# ours. Posts have no identity column, so they stay a delta; nothing else is
# writing to this database during the run.
KEY_HASH = None

def _post_rows():
    with psycopg.connect(DSN) as c:
        return c.execute("select count(*) from skribl_posts").fetchone()[0]

def _our_events(state):
    with psycopg.connect(DSN) as c:
        return c.execute("select count(*) from skribl_rate_events "
                         "where bucket='posts' and state=%s and key_hash=%s",
                         (state, KEY_HASH)).fetchone()[0]

posts_before = _post_rows()

# --- server ------------------------------------------------------------------
# --log-level info makes gunicorn announce every worker boot and exit, which is
# how a crash-and-respawn becomes observable at all. Its stderr goes to a file
# rather than a pipe so it can be read after the burst without deadlocking.
GLOG = ROOT / "harness" / ".pg_gunicorn.log"
_glog = open(GLOG, "w+")
proc = subprocess.Popen(["gunicorn", "-w", str(WORKERS), "-b", f"127.0.0.1:{PORT}",
                         "--timeout", "60", "--log-level", "info", "app:app"],
                        cwd=str(ROOT), env=env,
                        stdout=subprocess.DEVNULL, stderr=_glog)


def worker_pids(master_pid):
    """Live worker PIDs, straight from /proc — the master's own children."""
    try:
        with open(f"/proc/{master_pid}/task/{master_pid}/children") as fh:
            return {int(x) for x in fh.read().split()}
    except OSError:
        return set()
base = f"http://127.0.0.1:{PORT}"
ready = False
for _ in range(120):
    if proc.poll() is not None:
        err = (proc.stderr.read() or b"").decode()[-300:]
        skip(f"gunicorn exited during startup: {err}")
    try:
        urllib.request.urlopen(base + "/skribl-pad", timeout=1); ready = True; break
    except urllib.error.HTTPError:
        ready = True; break
    except Exception:
        time.sleep(0.25)
if not ready:
    proc.terminate()
    skip("gunicorn never became ready")

# Wait for the full complement, then record the exact PIDs. Comparing this SET
# afterwards is what distinguishes "no worker died" from "the master survived" —
# a crashed worker is silently replaced, leaving the master alive and the worker
# count unchanged, which is precisely what the previous assertion could not see.
for _ in range(40):
    if len(worker_pids(proc.pid)) >= WORKERS:
        break
    time.sleep(0.25)
pids_before = worker_pids(proc.pid)

print("\nCONCURRENCY — 12 processes-wide requests, quota 2")
payload = {"title": "pg concurrency",
           "frames": [{"strokes": [], "strokeGroups": [], "background": {"color": "#101418"}}]}
out, lock = [], threading.Lock()
barrier = threading.Barrier(CONCURRENT)

def fire():
    barrier.wait()                      # a real barrier: all released together
    req = urllib.request.Request(base + "/api/skribls",
                                 data=json.dumps(payload).encode(),
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            code = r.status
    except urllib.error.HTTPError as e:
        code = e.code
    except Exception as e:
        code = f"{type(e).__name__}"
    with lock:
        out.append(code)

threads = [threading.Thread(target=fire) for _ in range(CONCURRENT)]
for t in threads:
    t.start()
for t in threads:
    t.join()

pids_after = worker_pids(proc.pid)
master_alive = proc.poll() is None
# Snapshot the log BEFORE terminating: our own shutdown makes every worker log
# "Worker exiting", which would otherwise read as four crashes.
_glog.flush()
glog_during = GLOG.read_text(errors="replace") if GLOG.exists() else ""
proc.terminate()
try:
    proc.wait(timeout=15)
except Exception:
    proc.kill()

# Resolve the identity hash the workers used, from the app itself.
#
# _rate_key moved from app.py into skribl.ratelimit when Skribl became a
# blueprint, so this probe must try both. And it must FAIL LOUDLY: it used to
# swallow a non-zero exit into KEY_HASH = "", which made both the committed and
# pending queries match zero rows. "pending == 0" then passed VACUOUSLY while
# "committed == QUOTA" failed — a result that looks like a rate-limiter bug and
# is actually a broken probe. An identity we cannot resolve is not a result.
_PROBE = ("import sys\n"
          "try:\n"
          "    from skribl.ratelimit import _rate_key\n"
          "except ImportError:\n"
          "    from app import _rate_key\n"
          "print(_rate_key('127.0.0.1'))\n")
_kh = subprocess.run([sys.executable, "-c", _PROBE],
                     cwd=str(ROOT), env=env, capture_output=True, text=True)
if _kh.returncode != 0 or not _kh.stdout.strip():
    skip("could not resolve the rate-limit identity hash from the app "
         f"({(_kh.stderr or '').strip().splitlines()[-1:] or ['no output']})")
KEY_HASH = _kh.stdout.strip().splitlines()[-1]
posts_after = _post_rows()
created = posts_after - posts_before
committed = _our_events("committed")
pending = _our_events("pending")
booted = glog_during.count("Booting worker")
exited = (glog_during.count("Worker exiting") + glog_during.count("was terminated")
          + glog_during.count("Worker failed to boot"))
try:
    GLOG.unlink()
except OSError:
    pass

check("the gunicorn master stayed alive", master_alive)
check(f"all {WORKERS} workers were running before the burst",
      len(pids_before) == WORKERS, f"{sorted(pids_before)}")
# The three assertions that actually close the gap the master check left open.
check("the SAME worker processes were alive afterwards — none died and respawned",
      pids_after == pids_before and len(pids_after) == WORKERS,
      f"before={sorted(pids_before)} after={sorted(pids_after)}")
check(f"gunicorn booted exactly {WORKERS} workers — no respawn was logged",
      booted == WORKERS, f"{booted} 'Booting worker' lines")
check("gunicorn logged no worker exit, termination or boot failure DURING the burst",
      exited == 0, f"{exited} exit/termination lines before shutdown")
check("every response was 201 or 429 — no 500s, no transport errors",
      set(out) <= {201, 429}, str(sorted(set(out))))
check(f"exactly {QUOTA} requests were admitted", out.count(201) == QUOTA, str(sorted(out)))
check(f"exactly {CONCURRENT - QUOTA} were refused", out.count(429) == CONCURRENT - QUOTA,
      str(sorted(out)))
check("no OVER-admission: PostgreSQL holds exactly two new post rows",
      created == QUOTA, f"{created} rows created")
check("no UNDER-admission: the quota was actually used, not merely blocked",
      created == QUOTA and out.count(201) == QUOTA)
check("HTTP admissions match committed database rows",
      out.count(201) == created, f"{out.count(201)} x 201 vs {created} rows")
check("exactly two rate events were promoted to committed",
      committed == QUOTA, f"committed rows for THIS run's identity={committed}")
check("no reservation was stranded in pending",
      pending == 0, f"pending rows for THIS run's identity={pending}")

print("\nSCOPE — what this does and does not establish")
check("recorded configuration is complete enough to interpret the result",
      bool(PG_VERSION) and WORKERS == 4 and CONCURRENT == 12 and QUOTA == 2,
      f"PostgreSQL {PG_VERSION}, {WORKERS} workers, {CONCURRENT} requests, quota {QUOTA}")
print("  NOTE: this closes multi-process over-admission for the TESTED configuration")
print("        only — this PostgreSQL version, default isolation, gunicorn's default")
print("        worker model, no induced failures, a single 12-request burst. It does")
print("        not establish behaviour under every isolation level, pooling")
print("        arrangement, failure mode, or production load.")

# ---------------------------------------------------------------------------
# v211 (v210 review F3): the CROSS-WORKER failed-post guarantee, on the
# backend a larger site actually runs. The claim under test:
#
#   after the host POST fails, no worker may count that failed reservation
#   against an immediate retry — even when the retry lands on a DIFFERENT
#   process.
#
# v209's SQLite fix keeps the release in process memory, which the reviewer
# rightly called process-local. The inference "PostgreSQL is fine because its
# cleanup write does not collide with SQLite's single writer" is exactly the
# kind of architectural inference this project has been burned by, so it is
# TESTED here, first, before it is allowed to become a contract. Two real
# gunicorn workers on one real PostgreSQL, a harness-owned host whose commit
# fails on a request header (app.py grows no test hook), cap 1, and every
# response stamped with its worker pid so "a different process" is a fact,
# not an assumption.
print("\nF3 — CROSS-WORKER: a failed post on worker A must not cost worker B's immediate retry")
F3_PORT = PORT + 1
F3_KEY = "pgf3-" + uuid.uuid4().hex[:12]
f3_env = dict(env, SKRIBL_RATE_HMAC_KEY=F3_KEY, SKRIBL_RATE_MAX_POSTS="2")
f3_log = open(ROOT / "harness" / ".pg_f3_gunicorn.log", "w+")
# ONE REQUEST PER PROCESS. gunicorn.conf.py gives every worker 8 threads
# (#796), and this host starts from the repo root, so it read that file: one
# process could then answer both retries at once, and "a different process"
# was a coin flip (main after #811, postgres 1/6: ['67879', '67879']).
# `--threads 1` makes these two sync workers again, one request each, which
# is what a claim about two processes needs.
f3 = subprocess.Popen(["gunicorn", "-w", "2", "--threads", "1", "-b", f"127.0.0.1:{F3_PORT}",
                       "--timeout", "60", "--log-level", "info",
                       "--pythonpath", str(ROOT / "harness"), "f3_host:app"],
                      cwd=str(ROOT), env=f3_env, stdout=subprocess.DEVNULL, stderr=f3_log)
f3_base = f"http://127.0.0.1:{F3_PORT}"
f3_ready = False
for _ in range(120):
    if f3.poll() is not None:
        break
    try:
        urllib.request.urlopen(f3_base + "/skribl-pad", timeout=1); f3_ready = True; break
    except Exception:
        time.sleep(0.25)
if not f3_ready:
    f3.terminate()
    check("F3 setup: the two-worker F3 host came up", False, "gunicorn never became ready")
else:
    def f3_post(fail=False):
        body = json.dumps({"frames": [{"strokes": [], "strokeGroups": [], "background": {"color": "#101418"}}]}).encode()
        hdr = {"Content-Type": "application/json"}
        if fail:
            hdr["X-Skribl-Fail-Commit"] = "1"
        req = urllib.request.Request(f3_base + "/api/skribls", data=body, headers=hdr)
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.status, r.headers.get("X-Skribl-Worker")
        except urllib.error.HTTPError as e:
            return e.code, e.headers.get("X-Skribl-Worker")

    # Find both workers by pid: hit the pad page until two distinct pids answer.
    #
    # CONCURRENTLY, and that is the whole point. Sequentially this probe would
    # send 40 requests and get 40 replies from the SAME worker maybe one run in
    # three: with gunicorn's sync workers every process blocks on accept() for
    # the same listening socket, and a request that arrives while both are idle
    # is not round-robined -- the kernel is free to keep waking whichever worker
    # it woke last, and it often does. A serial probe therefore never creates
    # the condition it is looking for. Firing a batch at once does: while worker
    # A is answering one request, the next has to go to B.
    #
    # This does not weaken the assertion. It still fails unless two distinct pids
    # answer; it just stops asking gunicorn to spread load it was never given.
    # (Measured before this change: four runs of an unrelated CSS-only diff gave
    # 20/20, 19/20, 19/20, 20/20 -- and on both failures the three F3 contract
    # assertions that follow passed WITH both workers answering, which is what
    # identified this as the probe's shape rather than a real defect.)
    seen = set()
    seen_lock = threading.Lock()

    def _probe_once():
        try:
            with urllib.request.urlopen(f3_base + "/skribl-pad", timeout=5) as r:
                pid = r.headers.get("X-Skribl-Worker")
        except Exception:
            return
        with seen_lock:
            seen.add(pid)

    for _ in range(8):
        threads = [threading.Thread(target=_probe_once) for _ in range(6)]
        for t in threads:
            t.start()
        for t in threads:
            t.join(10)
        if len(seen) >= 2:
            break
    check("F3 setup: two distinct worker processes are answering", len(seen) >= 2, str(seen))

    # The failing post. Whichever worker takes it is 'A'.
    st, worker_a = f3_post(fail=True)
    check("F3 setup: the injected host commit failure returns 5xx from worker A",
          st >= 500 and worker_a is not None, f"{st} from {worker_a}")

    # Immediate retries until one lands on a DIFFERENT worker. gunicorn's
    # scheduling is not ours to pick, so a retry may land on A first — and at
    # cap 1 a successful A retry then legitimately owns the only slot, which
    # would make B's 429 correct rather than a bug (a first draft of this pin
    # broke out at that point and proved nothing). Cap is 2 for this reason:
    # A's failed reservation, if it were counted, plus one successful retry
    # would fill the bucket; only if the failure is NOT counted does a retry
    # on B still fit. Every 429 from B before B has succeeded once is the
    # finding; a 201 from B is the contract.
    # Retry until the bucket fills, recording every outcome by worker. We
    # cannot choose which worker gunicorn hands each request to, so the claim
    # is made worker-agnostic and exact: with cap 2, EXACTLY TWO retries
    # succeed in total (across A and B) and the next is 429. If A's failed
    # reservation were counted by any worker, only ONE retry could succeed
    # before a 429. (A first draft asserted "B's retry is 201" and broke when
    # A happened to take both slots first — B's 429 was correct then.)
    # THE TWO RETRIES LAND ON BOTH WORKERS BY CONSTRUCTION. Sequential retries
    # let one worker answer both before the other saw a request; two threads
    # fired "at the same instant" only made that less likely: a post takes
    # milliseconds, and on main after #811 (postgres 1/6) one worker answered
    # both again, ['67879', '67879'], the contract rows green beside it. So
    # the first retry is HELD: its headers and the first byte of its body go,
    # and the worker that takes it waits for the rest (gunicorn's sync workers
    # serve one request at a time, below). The second retry, sent whole
    # meanwhile, can only be taken by the other worker. Then the first is let go.
    import socket
    f3_body = json.dumps({"frames": [{"strokes": [], "strokeGroups": [], "background": {"color": "#101418"}}]}).encode()

    def _held_open():
        s = socket.create_connection(("127.0.0.1", F3_PORT), timeout=30)
        s.sendall((f"POST /api/skribls HTTP/1.1\r\nHost: 127.0.0.1:{F3_PORT}\r\n"
                   f"Content-Type: application/json\r\nContent-Length: {len(f3_body)}\r\n"
                   "Connection: close\r\n\r\n").encode() + f3_body[:1])
        return s

    def _let_go(s):
        s.sendall(f3_body[1:])
        data = b""
        while True:
            chunk = s.recv(65536)
            if not chunk:
                break
            data += chunk
        s.close()
        head = data.split(b"\r\n\r\n", 1)[0].decode("latin-1").split("\r\n")
        worker = next((ln.split(":", 1)[1].strip() for ln in head[1:]
                       if ln.lower().startswith("x-skribl-worker:")), None)
        return int(head[0].split(" ")[1]), worker

    # The second goes on its own thread: were one process ever to serve both,
    # it would wait behind the held one, and the row says so instead of the
    # suite hanging on it.
    pair = {}
    held = _held_open()
    time.sleep(0.5)                       # a worker has it, and waits for its body
    second = threading.Thread(target=lambda: pair.__setitem__("second", f3_post(fail=False)))
    second.start()                        # so this one goes to the other worker
    second.join(timeout=5)
    pair["held"] = _let_go(held)
    second.join(timeout=40)
    outcomes = [pair.get("second", (None, None)), pair["held"]]
    # then one more, sequential, to show the cap is now full
    outcomes.append(f3_post(fail=False))
    succ = [(st, w) for st, w in outcomes if st == 201]
    workers_seen = {w for _, w in outcomes}
    check("F3: the two retries were handled by BOTH workers (one held open while the other was answered)",
          len({w for _, w in outcomes[:2]}) == 2, f"workers {[w for _, w in outcomes[:2]]}")
    check("F3 THE CONTRACT (PostgreSQL): EXACTLY the cap's worth of retries succeed across "
          "all workers — A's failed reservation is not counted by anyone (a counted stranded "
          "row would leave room for only one)", len(succ) == 2,
          f"{len(succ)} of {len(outcomes)} retries succeeded: {outcomes}")
    check("F3 control: the retry after the cap is 429 — the cap is real, the test is not vacuous",
          outcomes and outcomes[-1][0] == 429, str(outcomes[-1] if outcomes else None))
    check("F3 CROSS-WORKER: a success landed on the worker that did NOT fail — the release "
          "was visible across processes, not just in A's memory",
          any(w != worker_a for _, w in succ), f"A={worker_a} successes on {[w for _, w in succ]}")
    f3.terminate()
    try:
        f3.wait(timeout=10)
    except Exception:
        f3.kill()
f3_log.close()

# THE TALLY IS TAKEN AT THE FOOT OF THE FILE, NOT HERE. It used to be this
# line, which was the last line before the summary until a section was added
# below it -- and then `ok` counted the rows above while `len(results)` counted
# all of them, so the suite reported "20/25 passed" with every single row
# green and no FAILED line under it. CI went red on a tree where nothing was
# wrong, and the report said so in a way that looked like five silent
# failures. A count that is computed before the last thing that can change it
# is a stale number waiting for the next section.
print("\nBACKFILL — canvas sizes, against the payload shapes a real gallery holds")
# WHY THIS SECTION EXISTS, and it is the most expensive lesson in this file.
#
# v309 shipped, CI was green on every job, and the deploy died -- twice.
#
#     invalid input syntax for type numeric: "{"a":1}"
#     psycopg.OperationalError: consuming input failed: SSL error: unexpected
#     eof while reading
#
# The first was a cast running before the guard written above it, because
# PostgreSQL sorts WHERE quals by estimated cost. The second was the backend
# going away mid-statement: every JSON operator on a `json` column detoasts and
# re-parses the WHOLE document, and that statement called five of them per row.
#
# CI HAD RUN THE WHOLE CHAIN ON REAL POSTGRESQL and could not have caught
# either: this suite migrates a database whose rows it posted through the API,
# so every payload in it is well formed and none is large. The gap was the
# DATA, not the engine.
#
# The backfill is a command now (`python -m skribl.backfill_canvas`), so it cannot
# take a deploy with it -- and this is where its PostgreSQL extraction is
# driven against payloads chosen to be hostile.
_SHAPES = [
    ('an ordinary drawing',        '{"canvasSize":{"cssWidth":816,"cssHeight":612}}', (816, 612)),
    ('no canvasSize at all',       '{"frames":[]}', (None, None)),
    ('canvasSize null',            '{"canvasSize":null}', (None, None)),
    ('canvasSize a string',        '{"canvasSize":"816x612"}', (None, None)),
    ('canvasSize an array',        '{"canvasSize":["816","612"]}', (None, None)),
    ('canvasSize a boolean',       '{"canvasSize":true}', (None, None)),
    ('one edge only',              '{"canvasSize":{"cssWidth":816}}', (None, None)),
    ('a float edge',               '{"canvasSize":{"cssWidth":816.5,"cssHeight":612}}', (None, None)),
    ('a zero edge',                '{"canvasSize":{"cssWidth":0,"cssHeight":612}}', (None, None)),
    ('an edge past the cap',       '{"canvasSize":{"cssWidth":99999,"cssHeight":612}}', (None, None)),
    ('a numeric STRING edge',      '{"canvasSize":{"cssWidth":"816","cssHeight":612}}', (None, None)),
    ('a boolean edge',             '{"canvasSize":{"cssWidth":true,"cssHeight":612}}', (None, None)),
    # THE ROW THAT KILLED THE FIRST DEPLOY.
    ('an OBJECT where an edge goes', '{"canvasSize":{"cssWidth":{"a":1},"cssHeight":612}}', (None, None)),
    ('an ARRAY where an edge goes', '{"canvasSize":{"cssWidth":[816],"cssHeight":612}}', (None, None)),
    ('an exponent edge',           '{"canvasSize":{"cssWidth":1e3,"cssHeight":612}}', (None, None)),
    ('a payload that is an array', '[1,2,3]', (None, None)),
    ('a payload that is a string', '"a string"', (None, None)),
    # FILLABLE, AND BEHIND ALL OF THAT. A loop that cannot step past a row it
    # has no answer for never reaches these -- which is exactly the bug the
    # SQLite half of this fixture found.
    ('a square one',               '{"canvasSize":{"cssWidth":707,"cssHeight":707}}', (707, 707)),
    ('a wide one',                 '{"canvasSize":{"cssWidth":1024,"cssHeight":576}}', (1024, 576)),
]
try:
    import io as _io9                                             # noqa: E402
    import sqlalchemy as _sa9                                     # noqa: E402
    from sqlalchemy.orm import Session as _Session9               # noqa: E402
    sys.path.insert(0, str(ROOT))
    from skribl import backfill_canvas as _bf9                    # noqa: E402
    from skribl.validation import _payload_canvas as _pyc9        # noqa: E402

    _schema = "v309probe_" + uuid.uuid4().hex[:8]
    _eng9 = _sa9.create_engine(SA_DSN)
    with _eng9.begin() as _c9:
        _c9.exec_driver_sql(f'CREATE SCHEMA "{_schema}"')
    try:
        _eng9s = _sa9.create_engine(
            SA_DSN, connect_args={"options": f"-csearch_path={_schema}"})
        with _eng9s.begin() as _c9:
            _c9.exec_driver_sql(
                "CREATE TABLE skribl_posts (id serial primary key, "
                "payload_json json, canvas_w int, canvas_h int)")
            for _lbl, _pl, _want in _SHAPES:
                _c9.exec_driver_sql(
                    "INSERT INTO skribl_posts (payload_json) VALUES (%s)", (_pl,))
            _c9.exec_driver_sql("INSERT INTO skribl_posts (payload_json) VALUES (NULL)")

        _sess9 = _Session9(_eng9s)
        _err9 = None
        try:
            # A batch smaller than the run of unfillable rows, so the paging is
            # exercised rather than hidden by one batch spanning the table.
            _seen9, _filled9, _failed9 = _bf9.run(
                _sess9, batch=4, write=True, out=_io9.StringIO())
        except Exception as _e9:                                  # noqa: BLE001
            _err9, _seen9, _filled9, _failed9 = _e9, 0, 0, 1

        check("the backfill survives every payload shape a gallery holds",
              _err9 is None and not _failed9,
              f"{type(_err9).__name__}: {str(_err9)[:180]}" if _err9 else
              f"{_failed9} failed batches over {len(_SHAPES) + 1} shapes, "
              f"including the object-valued edge that exited the deploy")

        if _err9 is None:
            with _eng9s.connect() as _c9:
                _got9 = _c9.exec_driver_sql(
                    "SELECT canvas_w, canvas_h FROM skribl_posts ORDER BY id"
                ).fetchall()
            _rows9 = [(lbl, want, tuple(got))
                      for (lbl, _pl, want), got in zip(_SHAPES, _got9)]
            _bad9 = [r for r in _rows9 if r[1] != r[2]]
            check("...and fills in exactly what the app's own reader would",
                  not _bad9,
                  "; ".join(f"{lbl}: want {w} got {g}" for lbl, w, g in _bad9)
                  or f"{len(_rows9)} shapes agree with _payload_canvas")
            check("...and looked at EVERY row, including the ones behind the "
                  "unfillable run",
                  _seen9 == len(_SHAPES) + 1
                  and tuple(_got9[-3]) == (707, 707)
                  and tuple(_got9[-2]) == (1024, 576),
                  f"{_seen9} of {len(_SHAPES) + 1} looked at; tail {_got9[-3:]}")
            check("...and the SQL-NULL payload came through as null, not a crash",
                  tuple(_got9[-1]) == (None, None), str(_got9[-1]))
            # THE STATEMENT IS THE POINT. It must not name the payload column
            # in its result -- that is the difference between shipping a small
            # object over the wire and shipping a multi-megabyte document.
            _sql9 = _bf9._extract_sql("postgresql")
            check("...and the extraction sends the canvasSize object, not the payload",
                  "canvasSize" in _sql9
                  and "SELECT id, payload_json" not in _sql9,
                  f"{_sql9[:110]!r} \u2014 selecting payload_json is how a backfill "
                  f"pulls megabytes per row and loses the connection")
    finally:
        # CLOSE THE SESSION BEFORE DROPPING THE SCHEMA, and dispose the engine
        # that carries the search_path. `run()` leaves its session open with a
        # transaction still on it -- a dry run never commits, and even a writing
        # one is left idle-in-transaction after the last batch -- so it holds a
        # lock on skribl_posts. DROP SCHEMA CASCADE waits for that lock FOREVER:
        # this teardown hung the suite with no output at all, which reads
        # exactly like a suite that never started rather than one that finished.
        try:
            _sess9.close()
        except Exception:                                         # noqa: BLE001
            pass
        try:
            _eng9s.dispose()
        except Exception:                                         # noqa: BLE001
            pass
        with _eng9.begin() as _c9:
            _c9.exec_driver_sql(f'DROP SCHEMA "{_schema}" CASCADE')
        _eng9.dispose()
except Exception as _e9outer:                                     # noqa: BLE001
    check("the backfill is drivable on PostgreSQL", False,
          f"{type(_e9outer).__name__}: {str(_e9outer)[:200]}")

print("\nTHE GROUND AND THE PICTURE — two columns, read by describe_posts, filled by backfill_ground")
# After v330 (the owner's "Yes to both, build them", Nov 14): a host's tile
# lays the box around a drawing in its own ground, and a drawing made on a
# photo keeps that photo at its sides. describe_posts read both out of the
# payload, and on PostgreSQL the payload is plain `json`: every path read
# re-parses the whole drawing (measured on PG 16, 24 drawings: 80-260 ms a
# page for the ground's two reads, 310-425 ms with the picture's four). They
# are columns now (the revision is in the chain this suite migrates), written
# at post time; describe_posts reads the drawing, with #>> inside a CASE, only
# where a column is NULL, and `python -m skribl.backfill_ground` fills those
# in. Both driven here, each in a schema of its own, as the canvas command is
# above: describe_posts through a throwaway host (a column answers where it
# disagrees with the drawing; a NULL reads the drawing), and the command's
# PostgreSQL extraction against the shapes verify_migrations gives SQLite.
_GPIC = "data:image/png;base64," + "A" * 120000
_GSHAPES_PG = [
    ("a Pad drawing on the Pad's dark", '{"frames":[{"background":{"color":"#0D0F14"}}]}', ("#0d0f14", False)),
    ("a page on a photo", '{"frames":[{"background":{"color":"#fff"},"photo":{"data":"%s"}}]}' % _GPIC, ("#ffffff", True)),
    ("a page on the canvas it began on", '{"frames":[{"baseSnapshot":"%s"}]}' % _GPIC, ("", False)),
    ("the payload's own snapshot beside pages", '{"frames":[{"background":{"color":"#123"}}],"baseSnapshot":"%s"}' % _GPIC,
     ("#112233", False)),
    ("from before pages, on a photo", '{"background":{"color":"#ABC"},"photo":{"data":"%s"}}' % _GPIC, ("#aabbcc", True)),
    ("from before pages, plain", '{"background":{"color":"#f6f2ea"},"strokes":[]}', ("#f6f2ea", False)),
    ("a photo on the second page alone", '{"frames":[{"background":{"color":"#000000"}},{"photo":{"data":"x"}}]}',
     ("#000000", False)),
    ("a top-level photo beside pages", '{"frames":[{}],"photo":{"data":"x"}}', ("", False)),
    ("no pages in the list, a top photo", '{"frames":[],"photo":{"data":"x"},"background":{"color":"#010203"}}',
     ("#010203", True)),
    # PostgreSQL's path operator reads a key "0" of an object as a first page,
    # which the player does not: the command asks the type of `frames` first.
    ("pages an object", '{"frames":{"0":{"photo":{"data":"x"}}},"background":{"color":"#0a0b0c"}}', ("#0a0b0c", False)),
    ("a first page that is words", '{"frames":["a page"],"photo":{"data":"x"}}', ("", False)),
    ("a first page that is null", '{"frames":[null],"background":{"color":"#111"}}', ("#111111", False)),
    ("an empty photo", '{"frames":[{"photo":{"data":""}}]}', ("", False)),
    ("a photo that is words", '{"frames":[{"photo":"data:image/png;base64,AAAA"}]}', ("", False)),
    ("a photo of 0", '{"frames":[{"photo":{"data":0}}]}', ("", False)),
    ("a photo of true", '{"frames":[{"photo":{"data":true}}]}', ("", True)),
    ("an empty first-page colour", '{"frames":[{"background":{"color":""}}],"background":{"color":"#456"}}',
     ("#445566", False)),
    ("a false first-page colour", '{"frames":[{"background":{"color":false}}],"background":{"color":"#456"}}',
     ("#445566", False)),
    ("a name for a colour", '{"frames":[{"background":{"color":"red"}}],"background":{"color":"#456"}}', ("", False)),
    ("a long string for a colour", '{"frames":[{"background":{"color":"#0d0f14; background: url(%s)"}}]}' % ("x" * 200),
     ("", False)),
    ("a number for a colour", '{"frames":[{"background":{"color":7}}]}', ("", False)),
    ("an object for a colour", '{"frames":[{"background":{"color":{"a":1}}}],"background":{"color":"#456"}}', ("", False)),
    ("a payload that is an array", '[1,2,3]', ("", False)),
    ("a payload that is a string", '"a string"', ("", False)),
    ("a square one on a photo", '{"frames":[{"background":{"color":"#fafafa"},"photo":{"data":"%s"}}]}' % _GPIC,
     ("#fafafa", True)),
    ("a plain one, last", '{"frames":[{"background":{"color":"#0d0f14"}}]}', ("#0d0f14", False)),
]
try:
    import io as _iog                                             # noqa: E402
    import sqlalchemy as _sag                                     # noqa: E402
    from sqlalchemy.orm import Session as _Sessiong               # noqa: E402
    sys.path.insert(0, str(ROOT))
    from skribl import backfill_ground as _bgg                    # noqa: E402

    _gschema = "groundprobe_" + uuid.uuid4().hex[:8]
    _geng = _sag.create_engine(SA_DSN)
    with _geng.begin() as _cg:
        _cg.exec_driver_sql(f'CREATE SCHEMA "{_gschema}"')
    _gopts = {"options": f"-csearch_path={_gschema}"}
    _gengs = _sessg = _ghost_db = None
    try:
        _gengs = _sag.create_engine(SA_DSN, connect_args=_gopts)
        with _gengs.begin() as _cg:
            _cg.exec_driver_sql("CREATE TABLE skribl_posts (id serial primary key, payload_json json, "
                                "ground varchar(7), on_photo boolean)")
            for _lbl, _pl, _want in _GSHAPES_PG:
                _cg.exec_driver_sql("INSERT INTO skribl_posts (payload_json) VALUES (%s)", (_pl,))
            _cg.exec_driver_sql("INSERT INTO skribl_posts (payload_json) VALUES (NULL)")
        _sessg = _Sessiong(_gengs)
        _wireg = _sessg.execute(_sag.text(_bgg._extract_sql("postgresql")), {"n": 1000, "last": 0}).fetchall()
        _sessg.rollback()
        _errg = None
        try:
            _seeng, _filledg, _failedg = _bgg.run(_sessg, batch=4, write=True, out=_iog.StringIO())
        except Exception as _eg:                                  # noqa: BLE001
            _errg, _seeng, _filledg, _failedg = _eg, 0, 0, 1
        check("the ground's backfill survives every payload shape a gallery holds on PostgreSQL",
              _errg is None and not _failedg,
              f"{type(_errg).__name__}: {str(_errg)[:180]}" if _errg else f"{_failedg} failed batches")
        if _errg is None:
            with _gengs.connect() as _cg:
                _gotg = [tuple(r) for r in _cg.exec_driver_sql(
                    "SELECT ground, on_photo FROM skribl_posts ORDER BY id").fetchall()]
            _badg = [(lbl, want, got) for (lbl, _pl, want), got in zip(_GSHAPES_PG, _gotg) if got != want]
            check("...and fills both columns as the player would paint them, on every shape (pages an object read as"
                  " none, as the player reads it)",
                  not _badg and _gotg[-1] == ("", False) and _seeng == len(_GSHAPES_PG) + 1,
                  "; ".join(f"{lbl}: want {w} got {g}" for lbl, w, g in _badg)[:400]
                  or f"{len(_gotg)} rows agree; {_seeng} looked at")
            _longg = max((len(str(v)) for r in _wireg for v in r[1:] if v is not None), default=0)
            check("...and only a few characters of each picture cross the wire, never the payload",
                  _longg <= _bgg.CUT and "SELECT id, payload_json" not in _bgg._extract_sql("postgresql"),
                  f"the longest value sent is {_longg} characters")
        _sessg.close()
        _sessg = None

        # describe_posts, as a host asks it, on the full table in its schema.
        from flask import Flask as _Flaskg                        # noqa: E402
        from flask_sqlalchemy import SQLAlchemy as _SQLAlchemyg   # noqa: E402
        import skribl as _skg                                     # noqa: E402
        from skribl.models import SkriblPost as _SPg              # noqa: E402
        with _gengs.begin() as _cg:
            _cg.exec_driver_sql("DROP TABLE skribl_posts")
        _SPg.__table__.create(bind=_gengs)
        _ghost = _Flaskg("pg-ground-host")
        _ghost.config.update(SQLALCHEMY_DATABASE_URI=SA_DSN, SECRET_KEY="pg-ground-host",
                             SQLALCHEMY_ENGINE_OPTIONS={"connect_args": _gopts})
        _ghost_db = _SQLAlchemyg()
        _ghost_db.init_app(_ghost)
        _skg.init_skribl(_ghost, session=lambda: _ghost_db.session, current_user_id=lambda: None, csrf=False)
        _GROWS = {
            # name: (payload, ground column, on_photo column, what describe_posts says)
            "on a photo, its columns NULL": ({"frames": [{"background": {"color": "#0d0f14"}, "photo": {"data": _GPIC}}]},
                                             None, None, ("#0d0f14", True)),
            "on the canvas it began on, NULL": ({"frames": [{"background": {"color": "#F6F2EA"}}], "baseSnapshot": _GPIC},
                                                None, None, ("#f6f2ea", False)),
            "plain, NULL": ({"frames": [{"background": {"color": "#0D0F14"}}]}, None, None, ("#0d0f14", False)),
            "on a photo, its columns saying otherwise": ({"frames": [{"background": {"color": "#0d0f14"},
                                                                      "photo": {"data": _GPIC}}]},
                                                         "#123456", False, ("#123456", False)),
            "plain, its columns saying otherwise": ({"frames": [{"background": {"color": "#0d0f14"}}]},
                                                    "", True, (None, True)),
        }
        with _ghost.app_context():
            _ghost_db.session.execute(_SPg.__table__.insert(), [
                {"public_id": f"pgg{k}", "title": name, "payload_json": pl, "has_audio": False, "visibility": "public",
                 "ground": g, "on_photo": o} for k, (name, (pl, g, o, _w)) in enumerate(_GROWS.items())])
            _ghost_db.session.commit()
            _said = _skg.describe_posts([f"pgg{k}" for k in range(len(_GROWS))])
            _ghost_db.session.rollback()
        _saidg = {name: ((_said.get(f"pgg{k}") or {}).get("ground"), (_said.get(f"pgg{k}") or {}).get("on_photo"))
                  for k, name in enumerate(_GROWS)}
        _wrongg = {n: (_saidg[n], v[3]) for n, v in _GROWS.items() if _saidg[n] != v[3]}
        # WHAT TAKES UP THE ROOM (skribl/room.py; Jan 1), on the engine a site runs on: a table's files, and a drawing's own header.
        _roomsaid = []
        with _ghost.app_context():
            _ghost_db.session.execute(_SPg.__table__.insert(), [
                {"public_id": "pgsong", "title": "a song", "payload_json": {"frames": [{"music": {"data": uuid.uuid4().hex * 20000}}]},
                 "has_audio": True, "visibility": "public"}])
            _ghost_db.session.commit()
            _roomall = _ghost_db.session.execute(_sag.text("SELECT pg_total_relation_size('skribl_posts')")).scalar()
            _sag.event.listen(_ghost_db.engine, "before_cursor_execute", lambda c, cur, q, *a: _roomsaid.append(" ".join(q.split())))
            _room = _skg.room_taken()
            _ghost_db.session.rollback()
        _roomby = {p["what"]: p for p in _room}
        check("PostgreSQL: what takes up the room is every byte of the tables there are, a drawing with a song apart from the others and"
              " counted, and no drawing is opened for it (pg_column_size, which reads a row's header)",
              sum(p["bytes"] for p in _room) == _roomall and set(_roomby) - {"empty"} == {"music", "drawings"} and _roomby["music"]["count"] == 1
              and _roomby["music"]["bytes"] > 5000 and _roomby["drawings"]["count"] == len(_GROWS)
              and any("pg_column_size(skribl_posts.payload_json)" in q for q in _roomsaid)
              and all("payload_json" not in q.replace("pg_column_size(skribl_posts.payload_json)", "") for q in _roomsaid),
              f"{_room}; {_roomall} in all; {_roomsaid}"[:600])
        check("PostgreSQL: describe_posts answers from the columns where they are (one that disagrees with the drawing"
              " answers), and reads the drawing (#>>, inside the CASE) only where they are NULL",
              not _wrongg, str(_wrongg) or str(_saidg))
    finally:
        # The session first, then the engines, then the schema (the canvas
        # block's note: an idle transaction holds a lock DROP SCHEMA waits on).
        try:
            if _sessg is not None:
                _sessg.close()
        except Exception:                                         # noqa: BLE001
            pass
        try:
            if _ghost_db is not None:
                with _ghost.app_context():
                    _ghost_db.session.remove()
                    _ghost_db.engine.dispose()
        except Exception:                                         # noqa: BLE001
            pass
        try:
            if _gengs is not None:
                _gengs.dispose()
        except Exception:                                         # noqa: BLE001
            pass
        with _geng.begin() as _cg:
            _cg.exec_driver_sql(f'DROP SCHEMA "{_gschema}" CASCADE')
        _geng.dispose()
except Exception as _egouter:                                     # noqa: BLE001
    check("the ground and the picture are drivable on PostgreSQL", False,
          f"{type(_egouter).__name__}: {str(_egouter)[:200]}")

# DRAFTS ARE SAVED ONE AT A TIME PER AUTHOR (the PRE-331 review's 2). A save
# checked the author's draft count and bytes, then inserted, with nothing
# holding the two together, so on PostgreSQL saves at once could each see
# room for one more and all insert. drafts.save_draft now takes a
# transaction-scoped advisory lock on the author first, as the post limiter
# does on the poster. Twelve saves at once through four workers by one
# signed-in author (the demo identity, signed in by its key, CSRF on): at a
# cap of two drafts two land; then, those deleted, at a 64 KB budget that
# one 40 KB drawing fits and two do not, one lands. Measured through the
# author's own list, so what counts is what was stored.
print("\nDRAFTS — saves at once by one author keep to the cap and the byte budget")
import http.cookiejar                                             # noqa: E402
import re                                                         # noqa: E402
DR_PORT = PORT + 2
DR_KEY = "pgdrafts-key-" + uuid.uuid4().hex
dr_env = dict(env, SKRIBL_DEMO_IDENTITY="pgdrafts-" + uuid.uuid4().hex[:8], SKRIBL_DEMO_LOGIN_KEY=DR_KEY,
              SKRIBL_CSRF_PROTECT="1", SKRIBL_MAX_DRAFTS="2", SKRIBL_MAX_DRAFT_BYTES=str(64 * 1024),
              SKRIBL_DEMO_INSECURE_COOKIE="1")   # the host is plain http on this box: the sign-in cookie may not be Secure
dr_log = open(ROOT / "harness" / ".pg_drafts_gunicorn.log", "w+")
dr = subprocess.Popen(["gunicorn", "-w", str(WORKERS), "-b", f"127.0.0.1:{DR_PORT}",
                       "--timeout", "60", "--log-level", "info", "app:app"],
                      cwd=str(ROOT), env=dr_env, stdout=subprocess.DEVNULL, stderr=dr_log)
dr_base = f"http://127.0.0.1:{DR_PORT}"
dr_ready = False
for _ in range(120):
    if dr.poll() is not None:
        break
    try:
        urllib.request.urlopen(dr_base + "/skribl-pad", timeout=1); dr_ready = True; break
    except Exception:
        time.sleep(0.25)
try:
    if not dr_ready:
        check("DRAFTS setup: the four-worker host came up", False, "gunicorn never became ready")
    else:
        _jar = http.cookiejar.CookieJar()
        _op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(_jar))
        # Signed in as the owner does, by posting the key from the page's
        # form (a key in the address signs nobody in).
        _op.open(urllib.request.Request(dr_base + "/demo-login",
                                        data=urllib.parse.urlencode({"key": DR_KEY}).encode()), timeout=10).read()
        _m = re.search(r'SKRIBL_CSRF_TOKEN = "([^"]+)"', _op.open(dr_base + "/skribl-pad", timeout=10).read().decode())
        _tok = _m.group(1) if _m else ""

        def _call(method, path, body=None):
            req = urllib.request.Request(dr_base + "/api/drafts" + path, method=method,
                                         data=None if body is None else json.dumps(body).encode(),
                                         headers={"Content-Type": "application/json", "X-Skribl-CSRF": _tok})
            try:
                with _op.open(req, timeout=30) as r:
                    return r.status, json.loads(r.read() or b"null")
            except urllib.error.HTTPError as e:
                return e.code, None
            except Exception as e:                                # noqa: BLE001
                return type(e).__name__, None

        def _burst(body):
            codes, lk, bar = [], threading.Lock(), threading.Barrier(CONCURRENT)
            def one():
                bar.wait()
                c, _ = _call("POST", "", body)
                with lk:
                    codes.append(c)
            ts = [threading.Thread(target=one) for _ in range(CONCURRENT)]
            for t in ts:
                t.start()
            for t in ts:
                t.join(90)
            return codes

        def _listed():
            st, data = _call("GET", "")
            return (data or {}).get("items", []) if st == 200 else None

        def _clear():
            for it in _listed() or []:
                _call("DELETE", "/" + it["id"])

        _st0, _ = _call("GET", "")
        check("DRAFTS setup: signed in with CSRF, the author's list answers", _st0 == 200 and bool(_tok), f"{_st0}, token {bool(_tok)}")
        _clear()
        # 15 KB each, so two fit the 64 KB budget and the count is what binds.
        # Without the lock this row still held at two in every run (the bytes
        # row below is the one that went red, storing two to four); it was
        # shown red by taking the count check out of save_draft (five stored).
        _pts = []
        while len(json.dumps(_pts)) < 15 * 1024:
            _pts.append({"x": len(_pts) % 500, "y": len(_pts) % 400, "t": len(_pts) * 8})
        _small = {"kind": "pad", "title": "at once", "payload": {"version": 1, "strokes": _pts, "strokeGroups": [len(_pts)]}}
        _codes = _burst(_small)
        _items = _listed()
        check(f"at a cap of two drafts, {CONCURRENT} saves at once by one author: two are stored, the rest refused (409)",
              _items is not None and len(_items) == 2 and _codes.count(201) == 2 and _codes.count(409) == CONCURRENT - 2,
              f"answers {sorted(map(str, _codes))}; stored {None if _items is None else len(_items)}")
        _clear()
        _pts = []
        while len(json.dumps(_pts)) < 40 * 1024:
            _pts.append({"x": len(_pts) % 500, "y": len(_pts) % 400, "t": len(_pts) * 8})
        _big = {"kind": "pad", "title": "40 KB", "payload": {"version": 1, "strokes": _pts, "strokeGroups": [len(_pts)]}}
        _codes = _burst(_big)
        _items = _listed()
        check(f"at a 64 KB budget one 40 KB drawing fits: {CONCURRENT} saves at once store one, the rest refused (409)",
              _items is not None and len(_items) == 1 and _codes.count(201) == 1 and _codes.count(409) == CONCURRENT - 1,
              f"answers {sorted(map(str, _codes))}; stored {None if _items is None else len(_items)}")
        _clear()
finally:
    dr.terminate()
    try:
        dr.wait(10)
    except Exception:                                             # noqa: BLE001
        dr.kill()

print("\n" + "=" * 60)
ok = sum(1 for o, _ in results if o)
print(f"{ok}/{len(results)} passed")
for o, n in results:
    if not o:
        print(f"  FAILED: {n}")
# AND THE ARITHMETIC HAS TO AGREE WITH THE ROWS. A shortfall with nothing listed
# under it is not a test failure, it is an accounting failure in this file, and
# it reads exactly like the former -- which is what sent somebody looking for a
# bug in the backfill that was never there. Say which it is.
_missing = len(results) - ok - sum(1 for o, _ in results if not o)
if _missing:
    print(f"  !! {_missing} assertions are unaccounted for: the pass count was "
          f"taken before every row had been appended. This is a bug in "
          f"verify_postgres.py, not in the tree under test.")
raise SystemExit(0 if ok == len(results) else 1)
