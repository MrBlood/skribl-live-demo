#!/bin/bash
# Flip's own suite of the Bloob, asked of the iPhone's engine (Playwright's WebKit, on Linux), and the Pad's again, since the module is one: each part by itself.
set -u; cd "$(dirname "$0")/../../.."; harness/lab/pad/boot.sh 5001; export SKRIBL_BASE=http://127.0.0.1:5001 PADBLOOB_ENGINE=webkit FLIPBLOOB_ENGINE=webkit
f() { FLIPBLOOB_ONLY=$1 timeout 500 python harness/verify_flipbloob.py > /tmp/fb-$1.txt 2>&1; }; q() { PADBLOOB_ONLY=$1 timeout 500 python harness/verify_padbloob.py > /tmp/pb-$1.txt 2>&1; }
f 2; f 1; q 2      # (these are timed, and read the screen: alone)
n=0; for i in 3 4 5 6 7 8 9 10 11 12 13 14; do f $i & n=$((n+1)); [ $((n % 4)) = 0 ] && wait; done; wait
for k in 1 2 3 4; do q 1; mv /tmp/pb-1.txt /tmp/pb-1-$k.txt; f 1; mv /tmp/fb-1.txt /tmp/fb-1-$k.txt; done; cp /tmp/pb-1-4.txt /tmp/pb-1.txt; cp /tmp/fb-1-4.txt /tmp/fb-1.txt      # (one row of the screen's pixels, now and then: asked four times)
n=0; for i in 3 9 10 11 15; do q $i & n=$((n+1)); [ $((n % 4)) = 0 ] && wait; done; wait
python harness/lab/pad/hopall.py webkit http://127.0.0.1:5001 /flip > /tmp/fb-hop.txt 2>&1
for i in 1 2 3 4 5 6 7 8 9 10 11 12 13 14 hop; do echo "=== flip $i"; cut -c1-1500 /tmp/fb-$i.txt | tail -30; done
for i in 1 2 3 9 10 11 15; do echo "=== pad $i"; grep -E "FAIL|passed|NOTE|Trace|Error" /tmp/pb-$i.txt | cut -c1-900; done
for k in 1 2 3 4; do echo "=== again $k"; grep -hE "FAIL|passed" /tmp/pb-1-$k.txt /tmp/fb-1-$k.txt | cut -c1-700; done
