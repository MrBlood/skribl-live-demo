#!/bin/bash
# The Pad's own suite of the Bloob, asked of the iPhone's engine (Playwright's WebKit, on Linux): each part by itself, four at a time.
set -u; cd "$(dirname "$0")/../../.."; harness/lab/pad/boot.sh 5001; export SKRIBL_BASE=http://127.0.0.1:5001 PADBLOOB_ENGINE=webkit
python - <<'P'
for p, a, w in (('harness/verify_bloob.py', 'b = p.chromium.launch()', 'p'),):
    s = open(p).read(); assert s.count(a) == 1, p; open(p, 'w').write(s.replace(a, "b = " + w + ".webkit.launch()"))
P
one() { PADBLOOB_ONLY=$1 timeout 500 python harness/verify_padbloob.py > /tmp/pb-$1.txt 2>&1; }
one 1; one 2      # (these two are timed, and read the screen: alone)
n=0; for i in 3 4 5 6 7 8 9 10 11 12 13 14; do one $i & n=$((n+1)); [ $((n % 4)) = 0 ] && wait; done; wait
timeout 500 python harness/verify_bloob.py > /tmp/pb-typing.txt 2>&1
timeout 200 python harness/lab/pad/tabs.py webkit > /tmp/pb-tabs.txt 2>&1
timeout 200 python harness/lab/pad/retry.py webkit > /tmp/pb-retry.txt 2>&1
python harness/lab/pad/hopall.py webkit http://127.0.0.1:5001 > /tmp/pb-hop.txt 2>&1
timeout 200 python harness/lab/pad/slow.py webkit > /tmp/pb-slow.txt 2>&1
timeout 600 python harness/webkit_smoke.py > /tmp/pb-smoke.txt 2>&1
for i in 1 2 3 4 5 6 7 8 9 10 11 12 13 14 typing tabs retry slow hop smoke; do echo "=== $i"; cut -c1-1500 /tmp/pb-$i.txt | tail -40; done
