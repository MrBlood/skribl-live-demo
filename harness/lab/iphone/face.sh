#!/bin/bash
# "Let it blink" (Dec 31), on Apple's own iPhone 17: the site as this branch has it, on this Mac.
set -u; HERE="$(cd "$(dirname "$0")" && pwd)"; cd "$HERE"; export LAB_OUT=/tmp/lab; mkdir -p $LAB_OUT /tmp/live
xcodebuild -version | tr '\n' ' '; sw_vers -productVersion
( ../pad/boot.sh 5001 > /tmp/boot.txt 2>&1; tail -4 /tmp/boot.txt; cd ../../.. && /tmp/lab-venv/bin/python3 harness/lab/faces/seatface.py 5001 /tmp/seat.js 2>&1 | tail -4 ) & BOOT=$!
( HOMEBREW_NO_AUTO_UPDATE=1 HOMEBREW_NO_INSTALL_CLEANUP=1 brew install -q xcodegen > /tmp/brew.txt 2>&1; python3 -m pip install -q --break-system-packages pillow > /tmp/pip.txt 2>&1 ) & TOOLS=$!
UDID=$(xcrun simctl list devices available -j | python3 -c "
import json,sys
d=json.load(sys.stdin)['devices']; a=[(k.split('iOS-')[-1],x['udid']) for k in d if 'iOS-26' in k for x in d[k] if x['name']=='iPhone 17']
a.sort(); print(a[-1][1]); print('iPhone 17, iOS', a[-1][0], file=sys.stderr)")
xcrun simctl boot "$UDID"; xcrun simctl bootstatus "$UDID" -b > /dev/null; echo "booted after ${SECONDS}s"
(exec python3 ../type/serve.py 8765 "$PWD") > /tmp/lab/said.txt 2>&1 & SERVE=$!
wait $TOOLS; xcodegen generate -q || cat /tmp/brew.txt
xcodebuild build-for-testing -project Lab.xcodeproj -scheme Lab -destination "generic/platform=iOS Simulator" -derivedDataPath /tmp/dd -quiet > /tmp/build.txt 2>&1 || grep -E "error|fail" /tmp/build.txt | head -30
echo "built after ${SECONDS}s"; wait $BOOT; [ -s /tmp/seat.js ] || { echo "NOBODY IS SEATED"; cat /tmp/boot.txt; exit 1; }
cp ../faces/sayface.js /tmp/lab/say.js; COOKIE=$(python3 -c "import json; s=json.loads(open('/tmp/seat.js').read()[len('window.SEAT = '):-2]); print(s['name']+'='+s['value'])")
go() { TEST_RUNNER_LAB_COOKIE="$COOKIE" TEST_RUNNER_LAB_OUT=/tmp/lab TEST_RUNNER_LAB_MARK="${MARK:-}" TEST_RUNNER_LAB_SITE=http://localhost:5001 TEST_RUNNER_LAB_SCRIPT=/tmp/lab/say.js xcodebuild test-without-building -project Lab.xcodeproj -scheme Lab -destination "id=$UDID" -derivedDataPath /tmp/dd "$@" >> /tmp/test.txt 2>&1; echo "tested after ${SECONDS}s"; }
T=-only-testing:LabUITests/Face; xcrun simctl ui "$UDID" appearance light
# (while a finger is down the test can take no picture, so this does, from outside, as fast as it goes)
( k=0; while :; do for n in a b; do if grep -q "press begins $n" /tmp/lab/said.txt && ! grep -q "press ends $n" /tmp/lab/said.txt; then sleep .7; k=$((k + 1)); xcrun simctl io "$UDID" screenshot "/tmp/live/$n$k.png" > /dev/null 2>&1; echo "live $n$k $(python3 -c 'import time; print(round(time.time(), 2))')" >> /tmp/live/said.txt; fi; done; sleep .1; done ) & LIVE=$!
go $T/test1Kept
kill $LIVE $SERVE; cat /tmp/live/said.txt; for n in a b; do f=$(ls /tmp/live/$n*.png 2>/dev/null | sort -V | head -1); [ -n "$f" ] && cp "$f" /tmp/lab/${n}2-kept.png; done
grep -E "error:|Test Case.*(passed|failed)" /tmp/test.txt | cut -c1-300 | head -30
echo "===== SAID"; cut -c1-1400 /tmp/lab/said.txt; echo "===== SERVER"; grep -E '" (4|5)[0-9][0-9] ' /tmp/lab-server.log | sort | uniq -c | head -20; echo "===== PICTURES"; LAB_BIG='none' python3 padpics.py
