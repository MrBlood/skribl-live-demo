#!/bin/bash
# A Bloob posted and read, on Apple's own iPhone 17: the site as this branch has it, on this Mac, with people and posts of the lab's (../pad/seat.py). Light, then dark, then a film of the glide.
set -u; HERE="$(cd "$(dirname "$0")" && pwd)"; cd "$HERE"; export LAB_OUT=/tmp/lab; mkdir -p $LAB_OUT
xcodebuild -version | tr '\n' ' '; sw_vers -productVersion
( ../pad/boot.sh 5001 > /tmp/boot.txt 2>&1; tail -4 /tmp/boot.txt; cd ../../.. && /tmp/lab-venv/bin/python3 harness/lab/pad/seat.py 5001 /tmp/seat.js 2>&1 | tail -3 ) & BOOT=$!
( HOMEBREW_NO_AUTO_UPDATE=1 HOMEBREW_NO_INSTALL_CLEANUP=1 brew install -q xcodegen > /tmp/brew.txt 2>&1; python3 -m pip install -q --break-system-packages pillow > /tmp/pip.txt 2>&1; swiftc -O frames.swift -o /tmp/frames > /tmp/swiftc.txt 2>&1 ) & TOOLS=$!
defaults write com.apple.iphonesimulator ConnectHardwareKeyboard -bool false
UDID=$(xcrun simctl list devices available -j | python3 -c "
import json,sys
d=json.load(sys.stdin)['devices']; a=[(k.split('iOS-')[-1],x['udid']) for k in d if 'iOS-26' in k for x in d[k] if x['name']=='iPhone 17']
a.sort(); print(a[-1][1]); print('iPhone 17, iOS', a[-1][0], file=sys.stderr)")
xcrun simctl boot "$UDID"; xcrun simctl bootstatus "$UDID" -b > /dev/null; echo "booted after ${SECONDS}s"
for d in com.apple.keyboard.preferences com.apple.Preferences; do for k in DidShowContinuousPathIntroduction DidShowGestureKeyboardIntroduction KeyboardDidShowProductivityTutorial; do xcrun simctl spawn "$UDID" defaults write $d $k -bool true; done; done
(exec python3 ../type/serve.py 8765 "$PWD") > /tmp/lab/said.txt 2>&1 & SERVE=$!
wait $TOOLS; xcodegen generate -q || cat /tmp/brew.txt
xcodebuild build-for-testing -project Lab.xcodeproj -scheme Lab -destination "generic/platform=iOS Simulator" -derivedDataPath /tmp/dd -quiet > /tmp/build.txt 2>&1 || grep -E "error|fail" /tmp/build.txt | head -30
echo "built after ${SECONDS}s"; wait $BOOT; [ -s /tmp/seat.js ] || { echo "NOBODY IS SEATED"; cat /tmp/boot.txt; exit 1; }
cat /tmp/seat.js ../pad/saypost.js > /tmp/lab/say.js
IDS=$(python3 -c "import json; s=json.loads(open('/tmp/seat.js').read()[len('window.SEAT = '):-2]); print(','.join(k+'='+v for k,v in s['posts'].items())+',link='+s['links']['mira'])"); echo "$IDS"
COOKIE=$(python3 -c "import json; s=json.loads(open('/tmp/seat.js').read()[len('window.SEAT = '):-2]); print(s['name']+'='+s['value'])")
go() { TEST_RUNNER_LAB_COOKIE="$COOKIE" TEST_RUNNER_LAB_OUT=/tmp/lab TEST_RUNNER_LAB_MARK="${MARK:-}" TEST_RUNNER_LAB_POSTS="$IDS" TEST_RUNNER_LAB_SITE=http://localhost:5001 TEST_RUNNER_LAB_SCRIPT=/tmp/lab/say.js xcodebuild test-without-building -project Lab.xcodeproj -scheme Lab -destination "id=$UDID" -derivedDataPath /tmp/dd "$@" >> /tmp/test.txt 2>&1; echo "tested after ${SECONDS}s"; }
T=-only-testing:LabUITests/Post
xcrun simctl ui "$UDID" appearance light
if [ "${ONLY:-}" = make ]; then
  go $T/test5Make
  xcrun simctl ui "$UDID" appearance dark; MARK=-dark go $T/test5Make
else
  [ "${ONLY:-}" = read ] && { go $T/test1Read $T/test3Song; } || go $T/test2Home $T/test4Toob $T/test3Song $T/test1Read $T/test6Link
  xcrun simctl io "$UDID" recordVideo --codec=h264 --force /tmp/lab/film.mov > /tmp/film.txt 2>&1 & FILM=$!
  for i in $(seq 60); do grep -q "ecording started" /tmp/film.txt 2>/dev/null && break; sleep 0.2; done; python3 -c "import time; print(time.time())" > /tmp/lab/film.at
  go $T/test9Film
  kill -INT $FILM; sleep 5
  xcrun simctl ui "$UDID" appearance dark; MARK=-dark go $T/test2Home
fi
kill $SERVE
grep -E "error:|Test Case.*(passed|failed)" /tmp/test.txt | cut -c1-300 | head -30
echo "===== SAID"; cut -c1-1000 /tmp/lab/said.txt; echo "===== SERVER"; grep -E '" (4|5)[0-9][0-9] ' /tmp/lab-server.log | sort | uniq -c | head -20; echo "===== PICTURES"; LAB_BIG='(a[1-6][a-z0-9-]*|b[1-3]|c[1-5]|d[1-4]|e([1-9]|1[01])|f[12])-' python3 padpics.py
