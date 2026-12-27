#!/bin/bash
# How it works, lost once, asked of the iPhone's engine twice: the loader as this branch has it (5001), and as main had it before, through a `preload` (5002).
set -u; cd "$(dirname "$0")/../../.."; rm -rf /tmp/before; mkdir /tmp/before; git archive HEAD | tar -x -C /tmp/before
cp harness/lab/pad/vendor-before.html /tmp/before/skribl/templates/skribl/_skribl_vendor.html
harness/lab/pad/boot.sh 5001; /tmp/before/harness/lab/pad/boot.sh 5002
for port in 5001 5002; do
  [ $port = 5001 ] && w=/tmp/now.txt || w=/tmp/was.txt
  ( SKRIBL_BASE=http://127.0.0.1:$port timeout 900 python harness/webkit_smoke.py | grep -A3 -E "HOW IT WORKS, LOST|FAIL|passed" ) > $w 2>&1 &
done; wait
for w in was now; do echo "=== $w"; cut -c1-400 /tmp/$w.txt; done; echo "=== end"
