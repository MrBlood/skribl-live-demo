#!/bin/bash
# The rows the iPhone's engine (Playwright's WebKit, on Linux) had red, again, and the link page's edge seen close to.
set -u; cd "$(dirname "$0")/../../.."; export BLOOBPOST_ENGINE=webkit BLOOBREAD_ENGINE=webkit; mkdir -p /tmp/p
r() { BLOOBREAD_ONLY=$1 timeout 400 python harness/verify_bloobread.py > /tmp/p/read-$1.txt 2>&1 || echo "exit $?" >> /tmp/p/read-$1.txt; }
w() { BLOOBPOST_ONLY=$1 timeout 400 python harness/verify_bloobpost.py > /tmp/p/post-$1.txt 2>&1 || echo "exit $?" >> /tmp/p/post-$1.txt; }
w 3; r 6; r 4; r 5; r 12; w 1; r 3
for f in post-3 read-6 read-4 read-5 read-12 post-1 read-3; do echo "=== $f $(grep -hE '^[0-9]+/[0-9]+ passed' /tmp/p/$f.txt | cut -c1-20)"; grep -hE "FAIL\]|^exit|Error:" /tmp/p/$f.txt | cut -c1-1600; done
grep -h "pressed, the words come" /tmp/p/post-3.txt | cut -c1-1500
harness/lab/pad/boot.sh 5001; python harness/lab/pad/seat.py 5001 /tmp/seat.js; ENG=webkit python harness/lab/pad/linkedge.py http://localhost:5001 /tmp/seat.js
