#!/bin/bash
# reds.sh RUN: every red suite of a run so far, and its red rows
R=repos/MrBlood/skribl-live-demo
for j in $(gh api "$R/actions/runs/$1/jobs?per_page=100" --jq '.jobs[] | select(.conclusion=="failure") | .id'); do f=/tmp/claude-0/s/369627140072/scratchpad/runs/j_$j.log; [ -s $f ] || gh api $R/actions/jobs/$j/logs > $f 2>/dev/null; echo "job $j $(gh api $R/actions/jobs/$j --jq .name)"; grep -E "verify_[a-z0-9]+\.py: FAIL" $f | cut -c30-420 | sort -u; done
