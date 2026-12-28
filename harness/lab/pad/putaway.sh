#!/bin/bash
# What was still on its way when a post's Pad was put away: main's walk as it was and as it is mended, in the iPhone's engine, on a server slow for just that file.
set -u; cd "$(dirname "$0")/../../.."; harness/lab/pad/boot.sh 5001; harness/lab/pad/boot.sh 5002
cp harness/lab/pad/smoke-before.py harness/smoke_before.py; cp harness/lab/pad/smoke-after.py harness/smoke_after.py
export PYTHONPATH="$PWD/harness/lab/slow" SLOW_FILE=how-pad-post.js SLOW_SECONDS=25
SKRIBL_BASE=http://127.0.0.1:5001 timeout 600 python harness/smoke_before.py > /tmp/before.txt 2>&1 &
SKRIBL_BASE=http://127.0.0.1:5002 timeout 600 python harness/smoke_after.py > /tmp/after.txt 2>&1 &
wait
for i in before after; do echo "=== $i"; grep -E "FAIL|passed|Trace|Error|SKIP|no request" /tmp/$i.txt | cut -c1-900; done
