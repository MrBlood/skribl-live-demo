#!/bin/bash
# picwait.sh SHA OUT: waits for Apple's iPhone to answer about that commit, unpacks its pictures into OUT, lays the owner's sheets, and says what it said
cd /tmp/flip-rig; R=repos/MrBlood/skribl-live-demo
for i in $(seq 40); do id=$(gh api "$R/actions/runs?head_sha=$1&per_page=5" --jq '.workflow_runs[] | select(.name=="lab") | .id' 2>/dev/null | head -1); [ -n "$id" ] && break; sleep 10; done
until [ "$(gh api $R/actions/runs/$id --jq .status 2>/dev/null)" = completed ]; do sleep 30; done
J=$(gh api "$R/actions/runs/$id/jobs?per_page=50" --jq '.jobs[] | select(.name=="iphone-flip") | .id'); gh api $R/actions/jobs/$J --jq '[.name,.conclusion,.started_at,.completed_at] | @tsv'
gh api $R/actions/jobs/$J/logs > $2.log; rm -rf $2; /tmp/skribl-venv/bin/python3 lab/harness/lab/iphone/read.py $2.log $2 > $2.txt
grep -E "Test Case.*(passed|failed)|== NOT|== not |errs \[[^]]+\]" $2.txt | cut -c1-220; echo "ok lines: $(grep -c '== ok' $2.txt); pictures: $(ls $2 | wc -l)"
/tmp/skribl-venv/bin/python3 sheets.py $2
