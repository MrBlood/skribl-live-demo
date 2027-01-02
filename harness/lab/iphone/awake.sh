#!/bin/bash
# The screen stays on while a drawing plays (Jan 1), on Apple's own iPhone 17: does it say yes, in the tap, to the site as `cal/screen-on` has it (SITE, a worktree of it)?
set -u; HERE="$(cd "$(dirname "$0")" && pwd)"; cd "$HERE"; export LAB_OUT=/tmp/lab; mkdir -p $LAB_OUT; SITE=${SITE:-/tmp/site}
xcodebuild -version | tr '\n' ' '; sw_vers -productVersion
mkdir -p $SITE/harness/lab/pad; cp ../pad/{boot.sh,warm.py,seat.py,posts.json.gz} $SITE/harness/lab/pad/; git -C $SITE log --oneline -1
( $SITE/harness/lab/pad/boot.sh 5001 > /tmp/boot.txt 2>&1; tail -4 /tmp/boot.txt; cd $SITE && /tmp/lab-venv/bin/python3 harness/lab/pad/seat.py 5001 /tmp/seat.js 2>&1 | tail -3 ) & BOOT=$!
( HOMEBREW_NO_AUTO_UPDATE=1 HOMEBREW_NO_INSTALL_CLEANUP=1 brew install -q xcodegen > /tmp/brew.txt 2>&1 ) & TOOLS=$!
UDID=$(xcrun simctl list devices available -j | python3 -c "
import json,sys
d=json.load(sys.stdin)['devices']; a=[(k.split('iOS-')[-1],x['udid']) for k in d if 'iOS-26' in k for x in d[k] if x['name']=='iPhone 17']
a.sort(); print(a[-1][1]); print('iPhone 17, iOS', a[-1][0], file=sys.stderr)")
xcrun simctl boot "$UDID"; xcrun simctl bootstatus "$UDID" -b > /dev/null; echo "booted after ${SECONDS}s"
(exec python3 ../type/serve.py 8765 "$PWD") > /tmp/lab/said.txt 2>&1 & SERVE=$!
wait $TOOLS; xcodegen generate -q || cat /tmp/brew.txt
xcodebuild build-for-testing -project Lab.xcodeproj -scheme Lab -destination "generic/platform=iOS Simulator" -derivedDataPath /tmp/dd -quiet > /tmp/build.txt 2>&1 || grep -E "error|fail" /tmp/build.txt | head -30
echo "built after ${SECONDS}s"; wait $BOOT; [ -s /tmp/seat.js ] || { echo "NOBODY IS SEATED"; cat /tmp/boot.txt; exit 1; }
cat /tmp/seat.js ../awake/say.js > /tmp/lab/say.js
LINK=$(python3 -c "import json; s=json.loads(open('/tmp/seat.js').read()[len('window.SEAT = '):-2]); print('/s/'+s['links']['mira'])"); COOKIE=$(python3 -c "import json; s=json.loads(open('/tmp/seat.js').read()[len('window.SEAT = '):-2]); print(s['name']+'='+s['value'])")
T=-only-testing:LabUITests/Awake
TEST_RUNNER_LAB_COOKIE="$COOKIE" TEST_RUNNER_LAB_LINK="$LINK" TEST_RUNNER_LAB_OUT=/tmp/lab TEST_RUNNER_LAB_SITE=http://localhost:5001 TEST_RUNNER_LAB_SCRIPT=/tmp/lab/say.js xcodebuild test-without-building -project Lab.xcodeproj -scheme Lab -destination "id=$UDID" -derivedDataPath /tmp/dd $T/test1Link $T/test2Alone $T/test3Home $T/test4Again > /tmp/test.txt 2>&1; echo "tested after ${SECONDS}s"
kill $SERVE
grep -E "error:|Test Case.*(passed|failed)" /tmp/test.txt | cut -c1-300 | head -30
echo "===== SAID"; cut -c1-1200 /tmp/lab/said.txt; echo "===== SERVER"; grep -E '" (4|5)[0-9][0-9] ' /tmp/lab-server.log | sort | uniq -c | head -20
