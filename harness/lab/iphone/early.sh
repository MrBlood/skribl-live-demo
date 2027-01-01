#!/bin/bash
# The pen is there as soon as the paper is (Dec 31), on Apple's own iPhone 17: the site as this branch has it, on this Mac, its editors' own files held back by a switch.
set -u; HERE="$(cd "$(dirname "$0")" && pwd)"; cd "$HERE"; export LAB_OUT=/tmp/lab; mkdir -p $LAB_OUT
xcodebuild -version | tr '\n' ' '; sw_vers -productVersion
( ../pad/boot.sh 5001 > /tmp/boot.txt 2>&1; tail -3 /tmp/boot.txt; lsof -ti :5001 | xargs kill; sleep 1; cd ../../..
  export DATABASE_URL=sqlite:////tmp/lab-5001.db SECRET_KEY=lab SKRIBL_ALLOW_SQLITE=1 SKRIBL_STAND_IN=0 SKRIBL_RATE_MAX_POSTS=100000 SKRIBL_SOCIAL_HOME_HOSTS=localhost BLOOBY_LOCK=0 SKRIBL_CSRF_PROTECT=1
  nohup /tmp/lab-venv/bin/python3 harness/lab/early/held.py 5001 > /tmp/lab-server.log 2>&1 & sleep 3; curl -s -o /dev/null -w "the Pad answers %{http_code}, held back by a switch\n" http://127.0.0.1:5001/skribl-pad ) & BOOT=$!
( HOMEBREW_NO_AUTO_UPDATE=1 HOMEBREW_NO_INSTALL_CLEANUP=1 brew install -q xcodegen > /tmp/brew.txt 2>&1; python3 -m pip install -q --break-system-packages pillow > /tmp/pip.txt 2>&1 ) & TOOLS=$!
UDID=$(xcrun simctl list devices available -j | python3 -c "
import json,sys
d=json.load(sys.stdin)['devices']; a=[(k.split('iOS-')[-1],x['udid']) for k in d if 'iOS-26' in k for x in d[k] if x['name']=='iPhone 17']
a.sort(); print(a[-1][1]); print('iPhone 17, iOS', a[-1][0], file=sys.stderr)")
xcrun simctl boot "$UDID"; xcrun simctl bootstatus "$UDID" -b > /dev/null; echo "booted after ${SECONDS}s"
(exec python3 ../type/serve.py 8765 "$PWD") > /tmp/lab/said.txt 2>&1 & SERVE=$!
wait $TOOLS; xcodegen generate -q || cat /tmp/brew.txt
xcodebuild build-for-testing -project Lab.xcodeproj -scheme Lab -destination "generic/platform=iOS Simulator" -derivedDataPath /tmp/dd -quiet > /tmp/build.txt 2>&1 || grep -E "error|fail" /tmp/build.txt | head -30
echo "built after ${SECONDS}s"; wait $BOOT; cp ../early/sayearly.js /tmp/lab/say.js
go() { TEST_RUNNER_LAB_OUT=/tmp/lab TEST_RUNNER_LAB_MARK="${MARK:-}" TEST_RUNNER_LAB_SITE=http://localhost:5001 TEST_RUNNER_LAB_SCRIPT=/tmp/lab/say.js xcodebuild test-without-building -project Lab.xcodeproj -scheme Lab -destination "id=$UDID" -derivedDataPath /tmp/dd "$@" >> /tmp/test.txt 2>&1; echo "tested after ${SECONDS}s"; }
T=-only-testing:LabUITests/Early; xcrun simctl ui "$UDID" appearance light; go $T/test0Free $T/test1Pad $T/test2Flip $T/test3Gone
kill $SERVE
grep -E "error:|Test Case.*(passed|failed)" /tmp/test.txt | cut -c1-300 | head -30
echo "===== SAID"; cut -c1-1200 /tmp/lab/said.txt; echo "===== SERVER"; grep -E '" (4|5)[0-9][0-9] ' /tmp/lab-server.log | sort | uniq -c | head; echo "===== PICTURES"; LAB_BIG='none' python3 padpics.py
