#!/bin/bash
# Posting a Bloob and reading one, asked of the iPhone's engine (Playwright's WebKit, on Linux): both suites, each part by itself; the ones that time things alone.
set -u; cd "$(dirname "$0")/../../.."; export BLOOBPOST_ENGINE=webkit BLOOBREAD_ENGINE=webkit; mkdir -p /tmp/p
r() { BLOOBREAD_ONLY=$1 timeout 400 python harness/verify_bloobread.py > /tmp/p/read-$1.txt 2>&1 || echo "exit $?" >> /tmp/p/read-$1.txt; }
w() { BLOOBPOST_ONLY=$1 timeout 400 python harness/verify_bloobpost.py > /tmp/p/post-$1.txt 2>&1 || echo "exit $?" >> /tmp/p/post-$1.txt; }
r 4; r 2; w 3
n=0; for i in 1 3 5 6 7 8 9 10 11 12 13; do r $i & n=$((n+1)); [ $((n % 3)) = 0 ] && wait; done; wait
n=0; for i in 1 2 4 5 6 7 8 9 10 12; do w $i & n=$((n+1)); [ $((n % 3)) = 0 ] && wait; done; wait
for f in read-{1..13} post-{1..12}; do [ -f /tmp/p/$f.txt ] || continue; echo "=== $f $(grep -hE '^[0-9]+/[0-9]+ passed' /tmp/p/$f.txt | cut -c1-20)"; grep -hE "FAIL\]|^exit|Error:" /tmp/p/$f.txt | cut -c1-1300; done
