#!/usr/bin/env bash
# Start Flask, run the named harness suite(s), tear down. Processes don't survive
# between tool calls in this sandbox, so server + test must share one invocation.
set -uo pipefail   # round 6, #10: a failing stage in the context-header
                   # pipelines must not silently yield a misleading value
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT" || exit 1

# The posting suite needs the table to exist. A fresh unzip has no instance/ DB,
# so create it up front — idempotent, safe to repeat.
# Round 6, #9: every variable the app reads is exported BEFORE anything imports
# it, so the db-init process and the server cannot see different environments.
export SKRIBL_RATE_MAX_POSTS="${SKRIBL_RATE_MAX_POSTS:-100000}"

# CI'S FACES (harness/ci-fonts.conf; release_run.ci_faces() has the story).
# A box whose fontconfig sends sans-serif to Inter, which CI's ubuntu-latest
# has not, reads every row about words fitting in a face CI never draws.
# Leave Inter out, unless the caller chose a configuration. On a box without
# Inter, CI's own included, nothing changes.
if [ -z "${FONTCONFIG_FILE:-}" ] && command -v fc-match >/dev/null 2>&1 \
   && fc-match -f '%{family}' sans-serif 2>/dev/null | grep -q '^Inter'; then
  export FONTCONFIG_FILE="$ROOT/harness/ci-fonts.conf"
fi


# --- provenance helpers -----------------------------------------------------
# The tree hash previously had two branches that hashed DIFFERENT FILE SETS:
# `git ls-files` lists tracked files INCLUDING harness/LAST-RUN.txt and
# SHA256SUMS, while the find fallback excluded them. Inside a checkout the hash
# therefore covered the very file this run is about to write, so it could never
# be reproduced. Both paths now apply the same exclusions.
_tree_files() {
  if git -C "$ROOT" rev-parse --git-dir >/dev/null 2>&1; then
    # ls-files lists TRACKED files, and a repo that has committed __pycache__
    # tracks .pyc bytecode — which the find branch below excludes. That made the
    # comment above ("Both paths now apply the same exclusions") false: in such a
    # checkout this banner reported a different hash from harness/RELEASE.md,
    # which computes its own list with find. Worse, .pyc content varies by
    # machine and Python build, so the checkout's hash was not reproducible on
    # any other machine. Observed on a real repository with 40 tracked .pyc
    # files: banner b11ffcef..., RELEASE.md 70cf761b....
    # instance/ is excluded here for the same reason: a tracked local database
    # would put a file the app WRITES AT RUNTIME into the hash of the tree.
    git -C "$ROOT" ls-files \
      | grep -v -e '__pycache__/' -e '\.pyc$' -e '^instance/'
  else
    (cd "$ROOT" && find . -type f \
        -not -path './.git/*' -not -path './instance/*' \
        -not -path '*/__pycache__/*' -not -name '*.pyc' \
        | sed 's|^\./||')
  # Generated documents are excluded along with the run record itself.
  # stamp_docs.py rewrites a stanza in README.md, harness/README.md and
  # docs/HANDOFF.md *from* LAST-RUN.txt, i.e. AFTER the run — so including them
  # meant the act of recording a result changed the tree whose hash had just
  # been recorded. The hash could never match the shipped archive, which is
  # exactly what an external review found. Excluding them makes it reproducible.
  # START-HERE.md joined that list when it was brought under stamp_docs.py:
  # a stamped document is written AFTER the run, so leaving it in the hash
  # meant recording a result changed the tree whose hash had just been
  # recorded — the exact defect the three above were excluded for. Anything
  # added to stamp_docs.py's TARGETS must be added here in the same edit.
  # v221: the two .pg gunicorn logs joined this list because release_run.py's
  # GENERATED already excluded them and this list did not — so the banner and
  # RELEASE.md printed DIFFERENT hashes for one tree whenever a PG run had
  # left a log behind (observed: banner f39f9853…, release_run cd56ff3a… on
  # the same archive). verify_docs' parity check missed it because its name
  # regex only matched .md/.txt — also fixed at v221. The two lists must stay
  # identical, including extensions the regex writer did not think of.
  fi | _drop_generated | LC_ALL=C sort
}

# THE GENERATED SET, ONCE. Two callers need it: the tree hash above excludes
# these because they are written AFTER the run, and _git_state below uses the
# same list to tell "the seal wrote its own evidence" apart from "somebody has
# uncommitted source changes". Those are opposite facts and a bare `-dirty`
# suffix reported them identically — the v282 seal said `0d88605-dirty` and an
# outside audit could not tell which it meant.
#
# The names stay SPELLED OUT below rather than built from a variable, because
# verify_docs.py's parity check scrapes this file for them as literal strings
# and compares the result with release_run.py's GENERATED. A name that reached
# the list through a variable would be invisible to that check and the two
# lists could drift apart in silence.
#
# WHICH ALSO MEANS: do not write an example of that flag pattern in a comment
# anywhere in this file. The scraper cannot tell prose from code, so an
# illustration of the syntax becomes a filename in the list — this comment
# said so using the syntax it was describing, and the parity check promptly
# failed on a file called "...". Second time this release: quoting a
# machine-read token inside prose is how the v281 stamp nearly deleted a
# section, when notes quoted the counts marker verbatim.
_drop_generated() {
  grep -vx -e 'harness/LAST-RUN.txt' -e 'SHA256SUMS' \
           -e 'README.md' -e 'harness/README.md' -e 'docs/HANDOFF.md' \
           -e 'START-HERE.md' -e 'harness/RELEASE.md' \
           -e 'harness/.pg_gunicorn.log' -e 'harness/.pg_f3_gunicorn.log' \
           -e 'harness/.pg_drafts_gunicorn.log' \
           -e 'harness/POSTGRES-ATTESTATION.txt' \
           -e 'harness/MP4-ATTESTATION.txt'
}

_tree_hash() {
  _tree_files | (cd "$ROOT" && tr '\n' '\0' | xargs -0 sha256sum 2>/dev/null) \
    | sha256sum | cut -d" " -f1
}

# A commit SHA describes the tree only if the working copy is clean. An
# uncommitted edit reported under a clean-looking SHA is exactly the kind of
# claim this banner exists to prevent.
_git_commit() {
  git -C "$ROOT" rev-parse --short HEAD 2>/dev/null || echo "(not a git checkout)"
}

# A commit SHA describes the tree only if the working copy is clean, and
# "clean" has two useful meanings here rather than one. Generated evidence is
# written into the tree DURING a run by design — harness/MP4-ATTESTATION.txt is
# dropped in mid-run so RELEASE.md can report the H.264 result on the tree it
# describes — so dirt inside the generated set is expected. Dirt OUTSIDE it is
# the reproducibility hole: source that no commit records.
#
# The banner enumerates which files, rather than printing a suffix, so a reader
# can see what the exception actually covered instead of taking it on trust.
_git_state() {
  local dirty src
  git -C "$ROOT" rev-parse --short HEAD >/dev/null 2>&1 || { echo "unknown"; return; }
  dirty=$(git -C "$ROOT" diff --name-only HEAD 2>/dev/null)
  [ -z "$dirty" ] && { echo "clean"; return; }
  src=$(printf '%s\n' "$dirty" | _drop_generated)
  if [ -z "$src" ]; then
    echo "generated-only dirty"
    printf '%s\n' "$dirty" | LC_ALL=C sort | sed 's/^/                            /'
  else
    echo "DIRTY OUTSIDE THE GENERATED SET — these are not recorded by any commit"
    printf '%s\n' "$src" | LC_ALL=C sort | sed 's/^/                            /'
  fi
}

# Isolated database per run (round 4, #7). This previously reused the repository
# instance/ DB, so row-delta assertions and "did this run start clean?" could not
# be answered honestly. SKRIBL_KEEP_DB=1 restores the old behaviour.
# A DATABASE_URL supplied by the caller used to be OVERWRITTEN unconditionally,
# so the only way to run the harness against PostgreSQL was SKRIBL_KEEP_DB=1 —
# which also gave up the fresh-database isolation. The banner then still printed
# "sqlite", so a Postgres run silently was not one. Isolation and engine choice
# are now independent: an explicit DATABASE_URL is honoured, and reset by
# dropping and recreating Skribl's tables rather than by making a new file.
if [ "${SKRIBL_KEEP_DB:-0}" = "1" ]; then
  DB_RESET="no (reusing existing DATABASE_URL)"
elif [ -n "${DATABASE_URL:-}" ]; then
  DB_RESET="yes (dropped and recreated Skribl's tables in the supplied DATABASE_URL)"
  python3 - <<'PYRESET' || exit 1
from app import app, db
try:
    from skribl.models import SkriblBase as _B
    md = _B.metadata
except ImportError:
    md = db.metadata
with app.app_context():
    md.drop_all(db.engine)
    md.create_all(db.engine)
PYRESET
else
  HARNESS_TMP="$(mktemp -d)"
  HARNESS_DB="$HARNESS_TMP/harness.db"
  export DATABASE_URL="sqlite:///$HARNESS_DB"
  DB_RESET="yes (fresh $HARNESS_DB)"
fi
python3 -c "from app import app, db; app.app_context().push(); db.create_all()" || exit 1

# The app rate-limits POST /api/skribls to 20/hour/IP. Several suites post, and
# together they sit just under that — so adding a few posting assertions anywhere
# starts producing mystery 429s instead of the real result. Raise the cap for
# harness runs (still overridable) so suites are deterministic and independent.
# COVERAGE NOTE (round 4, #8): this raises the cap on THIS shared server only, so
# nothing running against port 5001 exercises the limiter. That is no longer the
# whole story — verify_review.py launches its OWN server processes with small
# explicit quotas and DOES test quota sequencing, the attempt/post split and
# concurrent reservation. Don't delete those on the assumption it's untested.

# Reproducibility header (round 4, #7): a recorded run should state the conditions
# it was produced under, not only its results.
RUN_HEADER="$({
  echo "================ RUN CONTEXT ================"
  echo "UTC timestamp           : $(date -u +%Y-%m-%dT%H:%M:%SZ)"
  echo "Host                    : $(uname -sm)"
  echo "Tree SHA-256            : $(_tree_hash)"
  echo "Git commit              : $(_git_commit)"
  echo "Source state            : $(_git_state)"
  # SKRIBL_VERSION moved from app.py into the package when Skribl became a
  # blueprint. Look in both so the run header is never silently blank.
  echo "SKRIBL_VERSION          : $(grep -h -m1 "^SKRIBL_VERSION" "$ROOT/app.py" "$ROOT/skribl/core.py" 2>/dev/null | head -1 | cut -d'"' -f2)"
  echo "Python                  : $(python3 -c "import sys;print(sys.version.split()[0])")"
  echo "Flask                   : $(python3 -c "from importlib.metadata import version;print(version(\"flask\"))" 2>/dev/null || echo missing)"
  echo "SQLAlchemy              : $(python3 -c "from importlib.metadata import version;print(version(\"sqlalchemy\"))" 2>/dev/null || echo missing)"
  echo "Playwright              : $(python3 -c "from importlib.metadata import version;print(version(\"playwright\"))" 2>/dev/null || echo missing)"
  echo "Chromium                : $(python3 -c "from playwright.sync_api import sync_playwright
p=sync_playwright().start();b=p.chromium.launch();print(b.version);b.close();p.stop()" 2>/dev/null || echo unknown)"
  echo "DATABASE_URL class      : $(python3 -c "import os;print(os.environ.get('DATABASE_URL','sqlite (app default)').split(':')[0])")"
  echo "Faces                   : sans-serif draws in $(fc-match -f '%{family}' sans-serif 2>/dev/null || echo unknown)${FONTCONFIG_FILE:+ (FONTCONFIG_FILE $FONTCONFIG_FILE)}"
  echo "Database reset          : $DB_RESET"
  echo "SKRIBL_RATE_MAX_POSTS   : ${SKRIBL_RATE_MAX_POSTS}"
  echo "SKRIBL_RATE_MAX_ATTEMPTS: ${SKRIBL_RATE_MAX_ATTEMPTS:-(default)}"
  echo "SKRIBL_TRUSTED_PROXIES  : ${SKRIBL_TRUSTED_PROXIES:-(default 0)}"
  echo "SKRIBL_EMBED_ORIGINS    : ${SKRIBL_EMBED_ORIGINS:-(unset)}"
  echo "SKRIBL_CSP              : ${SKRIBL_CSP:-(default on)}"
  echo "Command                 : $0 $*"
  echo "============================================"
})"
printf '%s\n' "$RUN_HEADER"

# A timed-out or killed run leaves a server holding 5001. The next run then
# binds nothing, silently tests against the STALE TREE, and reports green — this
# cost a debugging cycle and produced three false failures. Refuse to proceed
# unless the port is genuinely ours.
if command -v fuser >/dev/null 2>&1; then
  fuser -k 5001/tcp 2>/dev/null || true
else
  pkill -f "flask --app app run --port 5001" 2>/dev/null || true
fi
sleep 1
if (command -v ss >/dev/null 2>&1 && ss -lnt 2>/dev/null | grep -q ":5001 "); then
  echo "Port 5001 is still held by another process. Refusing to run against a" >&2
  echo "server this script did not start — results would not describe this tree." >&2
  exit 1
fi

# THE SHARED SERVER COUNTS WHAT IT ASKS ITS DATABASE (harness/sqlcount.py: Flask's
# own command line, with a byte added to a file for each statement SQLAlchemy
# sends). Its size is read before and after each suite below, so the table of
# seconds at the end also says how many statements each suite put to this
# run's database. A suite that puts none there is the same run on sqlite and on
# PostgreSQL, and harness/shard.py (SAME_ON_BOTH) leaves it out of CI's
# postgresql lane; that table is where the list is measured from.
SQLCOUNT="$(mktemp)"
python3 "$ROOT/harness/sqlcount.py" "$SQLCOUNT" --app app run --port 5001 --no-reload > /tmp/flask.log 2>&1 &
FLASK_PID=$!
cleanup() {
  kill "${FLASK_PID:-}" 2>/dev/null || true
  rm -f "${SQLCOUNT:-}"
  [ -n "${HARNESS_TMP:-}" ] && rm -rf "$HARNESS_TMP"      # round 5, #8
  # return 0, and it is load-bearing. An EXIT trap's status REPLACES the status
  # the script exited with, and the line above is the last command in this
  # function: when HARNESS_TMP is empty the `[ -n ]` test is false, the && short
  # -circuits, cleanup returns 1, and a run that printed
  #     RESULT: PASS — every requested suite exited 0
  # exited 1 anyway.
  #
  # HARNESS_TMP is only set on the sqlite path (mktemp -d). A caller that
  # supplies its own DATABASE_URL never sets it — which is exactly the CI
  # postgres job, and why that job had NEVER gone green regardless of how many
  # suites passed. On 2d12b7c it reported 2718 assertions, 0 skipped, 0 suites
  # with problems, RESULT: PASS, and still failed the step.
  #
  # Reproduced locally with one suite: sqlite path exit 0, postgres path exit 1,
  # same suite, same result line. `bash -x` shows it exactly:
  #     + exit 0
  #     + cleanup
  #     + kill 22475
  #     + '[' -n '' ']'
  return 0
}
trap cleanup EXIT

READY=0
for _ in $(seq 1 40); do
  if ! kill -0 "$FLASK_PID" 2>/dev/null; then
    echo "Flask exited during startup." >&2; cat /tmp/flask.log >&2; exit 1
  fi
  if curl -sf -o /dev/null http://127.0.0.1:5001/skribl-pad; then READY=1; break; fi
  sleep 0.5
done
# Round 5, #9: previously this fell through after 40 tries and turned a startup
# failure into a pile of misleading browser errors.
if [ "$READY" -ne 1 ]; then
  echo "Flask did not become ready on port 5001." >&2; cat /tmp/flask.log >&2; exit 1
fi

RC=0
cd "$ROOT/harness" || exit 1

# No arguments means EVERY suite, not "no suites".
#
# Both CI jobs invoked this with no arguments, and the loop below simply ran zero
# times: TOTAL=0, BAD=0, and the script printed "PASS — every requested suite
# exited 0" and exited 0, because every one of the zero requested suites did
# indeed pass. A green CI job that tested nothing, under a comment claiming CI
# runs the full harness rather than a reduced subset.
if [ "$#" -eq 0 ]; then
  set -- verify_*.py
  echo "No suites named; running all $# of them."
fi
if [ "$#" -eq 0 ]; then
  echo "No verify_*.py suites found in $ROOT/harness — refusing to report a" >&2
  echo "result for an empty run." >&2
  exit 1
fi
LOGDIR="$(mktemp -d)"
TOTAL=0
BAD=0
SKIPPED=0
SUMMARY=""
TIMES=""

# WHAT FAILED, SAID AGAIN WHERE THE END OF THE LOG CAN SEE IT. A full battery
# prints some fifteen thousand lines and the aggregate below says only that a
# suite failed and how many of its checks passed. What failed sat thousands of
# lines up, so a viewer that shows the end of a job -- or a session that can
# read only a log's last lines -- saw "240/242 passed" and nothing it could act
# on (main's run for #406, Oct 11). Each failing suite's [FAIL] lines, or the
# end of its output when it crashed or timed out, are repeated once after the
# aggregate. Console only: the run record is unchanged. Each line leads with
# the suite's name, so neither of release_run.py's readers (its row pattern,
# which wants two spaces and a colon, and its failing-lines grep, which wants
# the marker first) counts a failure twice.
FAILED=""
_note_failures() {
  local hits
  hits="$(grep -E '^[[:space:]]*\[FAIL\]' "$2" | head -8 | cut -c1-300 || true)"
  [ -z "$hits" ] && hits="$(tail -6 "$2" | cut -c1-300 || true)"
  FAILED="$FAILED
$(printf '%s\n' "$hits" | sed -e 's/^[[:space:]]*//' -e "s/^/$1 | /" || true)"
}

for suite in "$@"; do
  echo "================ $suite ================"
  log="$LOGDIR/${suite%.py}.log"
  set +e
  # `timeout 600` alone was not enough: it signals only its DIRECT child, and a
  # suite's Playwright browser processes keep the output pipe open, so the shell
  # blocks on the read even after python is gone. A full 26-suite invocation
  # stalled indefinitely this way — never noticed before because LAST-RUN.txt
  # shows the harness has only ever been run in batches, not all at once.
  #
  # setsid puts the suite in its own process group; -k sends KILL if TERM is
  # ignored; and on a timeout the whole group is torn down so nothing is left
  # holding the pipe or a port.
  # verify_contrast reads every word on every sheet and drawer, both editors,
  # both themes, phone and desk; since the drawers joined it (v324) it takes
  # longer than 600s on CI, so it alone has a longer budget. 1500s held until
  # every tile and door it opens began to glide to what it opened (after
  # v330): 1429s on CI before, 1488s after, and one run cut off at 1500 with
  # every row it had read green (main after #814). A hang still ends here.
  # Then 1800s, until it took 1670s on sqlite and was cut off at 1800 on
  # postgresql with every row it had read green (main after #1216, Dec 5). Not
  # raised a third time: SPLIT, the light theme in verify_contrast and the dark
  # in verify_contrastdark (the same file, CONTRAST_SCHEME=dark), about 850 to
  # 975s each on CI. 1500s each leaves room to grow; a hang still ends here.
  # verify_musictimeline measured 570s on CI (harness/shard.py) against the
  # 600s every suite has, and a busy runner cut it off mid-run, its last rows
  # green (main after #865): 900s for it alone. A hang still ends here.
  # verify_socialposts has a section for each build of the site's posts and
  # of the screens round them, twenty-three by now: 548s on CI's sqlite
  # lane and cut off at 600 on the postgresql one, in section 22 with every
  # row it had read green (main after #1029, Nov 21; harness/shard.py still
  # weighs it 500). 900s for it alone. A hang still ends here. ITS NEXT
  # SECTION BELONGS IN A SUITE OF ITS OWN: a budget is raised once. Ten more
  # came in it all the same, until it took 862s on sqlite and was cut off at
  # 900 on postgresql in section 33 with every row it had read green (main
  # after #1220, Dec 5). Not raised again: SPLIT, the first half in
  # verify_socialposts and the rest in verify_socialposts2 (the same file,
  # SOCIALPOSTS_HALF=2; its FIRST_HALF says which is which). 900s each leaves
  # room to grow; a hang still ends here.
  # verify_socialcomments measured 596s on CI (harness/shard.py weighs it 600)
  # and 573 and 580s in the v331 seal's starts here, against the 600s every
  # suite has; the fifth start cut it off at 600 in its last section, section
  # 53, with every row it had read green. 900s for it alone. A hang still
  # ends here. ITS NEXT SECTION BELONGS IN A SUITE OF ITS OWN: a budget is
  # raised once.
  # verify_parity measured 490s on CI (harness/shard.py) and 512.8s in the
  # v331 seal's fourth start here, 85% of its 600: the first suite the dry
  # run named (release_run.near_budget(), above 80% on CI), before any run
  # cut it off. 900s for it alone. A hang still ends here. ITS NEXT SECTION
  # BELONGS IN A SUITE OF ITS OWN: a budget is raised once.
  # verify_socialdrawback measured 530s on CI (main's runs after #1430, #1431
  # and #1432; harness/shard.py, re-weighed Dec 20), 88% of its 600: named by
  # release_run.near_budget() the day the table was measured again, before any
  # run cut it off. 900s for it alone. A hang still ends here. ITS NEXT
  # SECTION BELONGS IN A SUITE OF ITS OWN: a budget is raised once.
  budget=600
  [ "$suite" = "verify_contrast.py" ] && budget=1500
  [ "$suite" = "verify_contrastdark.py" ] && budget=1500
  [ "$suite" = "verify_musictimeline.py" ] && budget=900
  [ "$suite" = "verify_socialposts.py" ] && budget=900
  [ "$suite" = "verify_socialposts2.py" ] && budget=900
  [ "$suite" = "verify_socialcomments.py" ] && budget=900
  [ "$suite" = "verify_parity.py" ] && budget=900
  [ "$suite" = "verify_socialdrawback.py" ] && budget=900
  t0="$(date +%s%N)"
  q0="$(stat -c %s "$SQLCOUNT" 2>/dev/null || echo 0)"
  setsid timeout -k 15 "$budget" python3 "$suite" >"$log" 2>&1 &
  suite_pid=$!
  wait "$suite_pid"
  rc=$?
  t_tenths=$(( ($(date +%s%N) - t0) / 100000000 ))
  q1="$(stat -c %s "$SQLCOUNT" 2>/dev/null || echo 0)"
  TIMES="$TIMES
$suite $((t_tenths / 10)).$((t_tenths % 10)) $((q1 - q0))"
  if [ "$rc" -ge 124 ]; then
    kill -KILL -"$suite_pid" 2>/dev/null || true
    echo "  (suite exceeded its ${budget}s budget and its process group was killed)" >>"$log"
  fi
  set -e
  cat "$log"
  echo "---- $suite exit=$rc ----"

  # Machine-generated accounting (round 7, #3). The previous aggregate was typed
  # by hand from grepped output, and a suite that CRASHED printed neither a
  # summary nor the word FAILED — so a hand-rolled "grep -c FAILED" reported zero
  # failures for a run containing a traceback. The total below is parsed from
  # each suite's own summary line, and a missing summary is itself an error.
  # `|| true` is load-bearing: with `set -e` active, a command substitution whose
  # command fails aborts the script. grep exits 1 when there is no summary line —
  # i.e. exactly when a suite CRASHED or SKIPPED — so without this the runner
  # silently stopped instead of reporting the very cases it exists to catch.
  # The `$` anchor here was wrong, and it hid real failures. Suites do not agree
  # on one summary format: some print
  #     32/33 passed  FAILURES: the verify command expects the real count
  # on a single line. That does not match an anchored pattern, so the runner
  # concluded NO SUMMARY and reported the suite as "crashed before reporting" —
  # the one classification that says nothing about what failed. A failing suite
  # and a suite killed mid-run became indistinguishable, and at least one real
  # assertion failure (verify_amber, in a batch, passing standalone) was written
  # off as a flake because of it. The counts are still anchored at the START of
  # the line so a mid-sentence "1/2 passed" cannot be mistaken for a summary.
  line="$(grep -E '^[0-9]+/[0-9]+ passed' "$log" | tail -1 || true)"

  # Exit 77 means the suite declined to run because a prerequisite was absent.
  # A SKIP contributes ZERO assertions and is reported separately: it must never
  # read as evidence that whatever it covers was actually tested.
  if [ "$rc" -eq 77 ]; then
    SKIPPED=$((SKIPPED + 1))
    reason="$(grep -m1 '^SUITE-SKIPPED:' "$log" | sed 's/^SUITE-SKIPPED: //' || true)"
    SUMMARY="$SUMMARY
  $suite: SKIPPED (0 assertions) — ${reason:-no reason given}"
    continue
  fi

  # A SUITE THAT PRINTED A RED ROW AND SAID IT PASSED IS RED (Dec 27:
  # verify_bloobpost read the wrong field of its rows, so it ended "49/49
  # passed" whatever it had printed). No suite of a green run prints one.
  if [ "$rc" -eq 0 ] && grep -qE '^[[:space:]]*\[FAIL\]' "$log"; then
    echo "  $suite printed a red row and exited 0: its own count is wrong"
    rc=1
  fi

  if [ "$rc" -ne 0 ] || [ -z "$line" ]; then
    BAD=$((BAD + 1)); RC=1
    _note_failures "$suite" "$log"
    if [ -z "$line" ]; then
      SUMMARY="$SUMMARY
  $suite: ERROR — exit $rc, NO assertion summary (crashed before reporting)"
    else
      SUMMARY="$SUMMARY
  $suite: FAIL — exit $rc, $line"
    fi
  else
    n="${line%%/*}"
    d="${line#*/}"; d="${d%% *}"
    # Defence in depth: the summary line is the suite's own count of failures,
    # so believe it even when the exit code lies. verify_prefix.py exited 0
    # unconditionally for its whole life; a 4-assertion regression there was
    # aggregated as "ok — 29/33 passed" inside a PASS run. The exit-code fix
    # lives in that suite; this check refuses the CLASS: any suite whose own
    # summary says X/Y with X<Y is a FAIL, whatever it exited with.
    if [ "$n" -lt "$d" ]; then
      BAD=$((BAD + 1)); RC=1
      _note_failures "$suite" "$log"
      SUMMARY="$SUMMARY
  $suite: FAIL — exit $rc but summary reports failures: $line"
    else
      TOTAL=$((TOTAL + n))
      SUMMARY="$SUMMARY
  $suite: ok — $line"
    fi
  fi
done

# SECONDS PER SUITE, slowest first, so the last lines of any log (a CI shard's
# included) say what each suite cost: harness/shard.py balances main's CI
# shards by these. Console only, like WHAT FAILED below, and in a shape
# neither of release_run.py's readers matches (no leading spaces, no colon,
# no [FAIL] marker). Printed before the aggregate, so what failed and the
# result stay the last lines.
echo
echo "================ SECONDS PER SUITE (slowest first; harness/shard.py) ================"
echo "(each line: the suite, its seconds, and the statements it put to the shared server's database)"
printf '%s\n' "$TIMES" | sed '/^$/d' | sort -k2,2 -rn || true
echo
# The same table where a later step can read it (CI's sqlite lane asks
# harness/shard.py whether a suite listed as the same on both databases still
# puts nothing to one). Outside the tree: it is no part of the run's record.
printf '%s\n' "$TIMES" | sed '/^$/d' > "${SKRIBL_SUITE_TABLE:-/tmp/skribl-suite-table.txt}" 2>/dev/null || true

echo "================ AGGREGATE (machine-generated) ================"
echo "suites requested : $#"
printf '%s\n' "$SUMMARY" | sed '/^$/d'
echo "assertions passed: $TOTAL   (skipped suites contribute 0)"
echo "suites skipped   : $SKIPPED"
echo "suites with problems: $BAD"
if [ -n "$FAILED" ]; then
  echo
  echo "================ WHAT FAILED (said again from above) ================"
  printf '%s\n' "$FAILED" | sed '/^$/d' | head -60 || true
fi

# Write the run record. LAST-RUN.txt was previously assembled BY HAND from this
# script's stdout — which is why its tree hash could never be reproduced, and why
# three different assertion totals ended up in three different documents. It is
# generated here now, and harness/stamp_docs.py stamps the docs from it.
{
  printf '%s\n\n' "$RUN_HEADER"
  echo "================ AGGREGATE (machine-generated) ================"
  echo "suites requested : $#"
  printf '%s\n' "$SUMMARY" | sed '/^$/d'
  echo "assertions passed: $TOTAL   (skipped suites contribute 0)"
  echo "suites skipped   : $SKIPPED"
  echo "suites with problems: $BAD"
} > "$ROOT/harness/LAST-RUN.txt" 2>/dev/null || true

# Stamp the docs from the record we just wrote. verify_docs.py runs DURING the
# suite loop, so it can only ever validate the PREVIOUS run's record — and the
# runner then overwrote it, invalidating what had just passed. Stamping here
# closes that loop: after any run, the generated stanzas describe THAT run.
# The generated docs are excluded from the tree hash, so this cannot change the
# tree whose hash was recorded moments earlier.
python3 "$ROOT/harness/stamp_docs.py" >/dev/null 2>&1 || true
if [ "$BAD" -eq 0 ] && [ "$SKIPPED" -eq 0 ]; then
  echo "RESULT: PASS — every requested suite exited 0 and reported a summary."
elif [ "$BAD" -eq 0 ]; then
  echo "RESULT: PASS WITH SKIPS — $SKIPPED suite(s) did not run. Their coverage is"
  echo "        NOT demonstrated by this run; see the SKIPPED lines above."
else
  echo "RESULT: FAIL — $BAD suite(s) did not complete cleanly. Do NOT report this as green."
fi
rm -rf "$LOGDIR"
exit $RC
