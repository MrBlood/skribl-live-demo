#!/bin/bash
# waitruns.sh RUN_ID...   Waits until each run has ended (asked every two minutes), then says every job that is not a plain success.
for r in "$@"; do
  while :; do
    s=$(gh api "repos/MrBlood/skribl-live-demo/actions/runs/$r" --jq '.status' 2>/dev/null)
    [ "$s" = "completed" ] && break
    sleep 120
  done
  echo "== run $r: $(gh api "repos/MrBlood/skribl-live-demo/actions/runs/$r" --jq '[.conclusion,.head_sha[0:8],.head_branch,.event,.updated_at] | @tsv')"
  gh api "repos/MrBlood/skribl-live-demo/actions/runs/$r/jobs?per_page=100" --jq '.jobs[] | [(.conclusion // .status),.name,(.id|tostring)] | @tsv' | sort | awk -F'\t' '{c[$1]++; if ($1!="success") print "   ", $0} END {for (k in c) print "   ", c[k], k}'
done
