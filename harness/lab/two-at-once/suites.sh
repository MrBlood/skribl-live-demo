#!/bin/bash
# suites.sh TREE JOBS LOGDIR suite... -- suites that boot a site of their own, each with a database of its own on the PostgreSQL (harness/owndb.py), JOBS side by side
T=$1; N=$2; L=$3; shift 3; mkdir -p "$L"
one() { t0=$(date +%s); cd "$1" || exit; DATABASE_URL="${PG:-postgresql://postgres@127.0.0.1:5433/postgres}" timeout 900 "${PY:-/tmp/skribl-venv/bin/python3}" "harness/$3.py" > "$2/$3.log" 2>&1; c=$?; echo "$3 exit $c $(grep -a -o '[0-9]*/[0-9]* passed' "$2/$3.log" | tail -1) $(( $(date +%s) - t0 ))s"; }
export -f one
printf '%s\n' "$@" | xargs -P "$N" -I{} bash -c "one $T $L {}"
