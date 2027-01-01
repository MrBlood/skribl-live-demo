#!/bin/bash
# parts.sh TREE SUITE LOGDIR PART... -- a suite's parts side by side on the PostgreSQL, one log each:   parts.sh ~/skribl-live-demo verify_atonce /tmp/logs 1 2,3 4 5
# SUITE's own variable is its name in capitals with _ONLY (ATONCE_ONLY, SONGSONCE_ONLY); DB=sqlite:////tmp/x.db asks SQLite.
T=$1; S=$2; L=$3; shift 3; mkdir -p "$L"; V=$(echo "${S#verify_}" | tr a-z A-Z)_ONLY
for p in "$@"; do
  ( cd "$T" && env "$V=$p" DATABASE_URL="${DB:-postgresql://postgres@127.0.0.1:5433/postgres}" timeout 300 "${PY:-/tmp/skribl-venv/bin/python3}" "harness/$S.py" > "$L/$S-$p.log" 2>&1; echo "$S $p exit $? $(tail -1 "$L/$S-$p.log" | cut -c1-200)" ) &
done; wait
