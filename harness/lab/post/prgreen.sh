#!/bin/bash
# prgreen.sh SHA   waits for the pull request's own quick check on that commit (event pull_request), says how it ended
R=repos/MrBlood/skribl-live-demo
for i in $(seq 90); do
  s=$(gh api "$R/actions/runs?head_sha=$1&event=pull_request&per_page=5" --jq '.workflow_runs[] | select(.path==".github/workflows/harness.yml") | [.id,.status,.conclusion] | @tsv' 2>/dev/null | head -1)
  [ "$(echo "$s" | cut -f2)" = completed ] && { echo "$s"; gh api "$R/actions/runs/$(echo "$s" | cut -f1)/jobs?per_page=100" --jq '.jobs[] | select(.conclusion!="skipped") | [.name,.conclusion] | @tsv'; exit 0; }
  sleep 20
done
echo "not ended: $s"
