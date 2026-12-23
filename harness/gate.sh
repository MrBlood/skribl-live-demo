#!/usr/bin/env bash
# THE MERGE GATE'S OWN LIST, HERE, BEFORE THE PUSH (WORKING-AGREEMENTS.md, "How
# work ships here"). The suites a pull request's smoke job runs, read out of its
# workflow so the two cannot differ, side by side: about a minute and a half.
#
#   PATH=/tmp/skribl-venv/bin:$PATH harness/gate.sh        (JOBS=3)
set -euo pipefail
cd "$(dirname "$0")/.."
suites=$(sed -n '/^ *\.\/harness\/run_harness\.sh \\$/,/[^\\]$/p' .github/workflows/harness.yml | grep -o 'verify_[a-z0-9]*\.py' | sort -u)
[ "$(echo "$suites" | wc -l)" -ge 20 ] || { echo "the smoke job's list was not found in .github/workflows/harness.yml"; exit 2; }
# shellcheck disable=SC2086
exec python3 harness/run_parallel.py -j "${JOBS:-3}" $suites
