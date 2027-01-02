#!/bin/bash
# watch.sh RUN...: says each run's end as it comes, and every job of it that is not green
R=repos/MrBlood/skribl-live-demo/actions/runs
for id in "$@"; do
  while :; do s=$(gh api $R/$id --jq '.status' 2>/dev/null); [ "$s" = completed ] && break; sleep 60; done
  echo "RUN $id $(gh api $R/$id --jq '[.head_branch,.head_sha[0:8],.conclusion] | @tsv')"
  for p in 1 2; do gh api "$R/$id/jobs?per_page=100&page=$p" --jq '.jobs[] | select(.conclusion!="success" and .conclusion!="skipped") | [.id,.name,.conclusion] | @tsv'; done
  echo "green: $(gh api "$R/$id/jobs?per_page=100" --jq '[.jobs[] | select(.conclusion=="success")] | length')"
done
