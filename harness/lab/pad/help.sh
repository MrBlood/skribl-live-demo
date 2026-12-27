#!/bin/bash
# How it works, lost once, asked of the iPhone's engine twice: the loader as this branch has it (5001), and as main had it before, through a `preload` (5002).
set -u; cd "$(dirname "$0")/../../.."; rm -rf /tmp/before; mkdir /tmp/before; git archive HEAD | tar -x -C /tmp/before
cp harness/lab/pad/vendor-before.html /tmp/before/skribl/templates/skribl/_skribl_vendor.html
harness/lab/pad/boot.sh 5001; /tmp/before/harness/lab/pad/boot.sh 5002
for port in 5001 5002; do
  [ $port = 5001 ] && w=/tmp/now.txt || w=/tmp/was.txt
  ( SKRIBL_BASE=http://127.0.0.1:$port timeout 300 python harness/lab/pad/retry.py webkit; SKRIBL_BASE=http://127.0.0.1:$port timeout 300 python harness/lab/pad/onetrip.py webkit; SKRIBL_BASE=http://127.0.0.1:$port timeout 900 python harness/webkit_smoke.py ) > $w 2>&1 &
done; wait
for w in was now; do echo "=== $w"; grep -vE "^    (blooby )?/" /tmp/$w.txt | cut -c1-400 | grep -E "lib/|trip|HOW IT WORKS|How it works|FAIL|passed|Traceback|Error" ; done
