#!/bin/bash
# The Bloob in the Pad, on Apple's own iPhone 17: the Pad as this branch has it, in Blooby's dress, on this Mac. Light, then dark, then a film of the glide.
set -u; HERE="$(cd "$(dirname "$0")" && pwd)"; cd "$HERE"; export LAB_OUT=/tmp/lab; mkdir -p $LAB_OUT
xcodebuild -version | tr '\n' ' '; sw_vers -productVersion
( ../pad/boot.sh 5001 > /tmp/boot.txt 2>&1; tail -4 /tmp/boot.txt ) & BOOT=$!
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
echo "built after ${SECONDS}s"; tail -3 /tmp/swiftc.txt; wait $BOOT
curl -sf -o /dev/null http://127.0.0.1:5001${LAB_PATH:-/skribl-pad} || { echo "THE PAD IS NOT UP"; cat /tmp/boot.txt; exit 1; }
(node ../pad/cat.js; node ../pad/flipcat.js; cat ../pad/say.js) > /tmp/lab/say.js
go() { TEST_RUNNER_LAB_OUT=/tmp/lab TEST_RUNNER_LAB_MARK="${MARK:-}" TEST_RUNNER_LAB_PATH="${LAB_PATH:-/skribl-pad}" TEST_RUNNER_LAB_SITE=http://localhost:5001 TEST_RUNNER_LAB_SCRIPT=/tmp/lab/say.js xcodebuild test-without-building -project Lab.xcodeproj -scheme Lab -destination "id=$UDID" -derivedDataPath /tmp/dd "$@" >> /tmp/test.txt 2>&1; echo "tested after ${SECONDS}s"; }
T=-only-testing:LabUITests/Pad
xcrun simctl ui "$UDID" appearance light
go $T/test1Write $T/test2Back $T/test3Play $T/test4PadWhileWriting $T/test5Push
xcrun simctl io "$UDID" recordVideo --codec=h264 --force /tmp/lab/film.mov > /tmp/film.txt 2>&1 & FILM=$!
for i in $(seq 60); do grep -q "ecording started" /tmp/film.txt 2>/dev/null && break; sleep 0.2; done; python3 -c "import time; print(time.time())" > /tmp/lab/film.at
go $T/test9Film
kill -INT $FILM; sleep 5
xcrun simctl ui "$UDID" appearance dark; MARK=-dark go $T/test1Write
kill $SERVE
grep -E "error:|Test Case.*(passed|failed)" /tmp/test.txt | cut -c1-300 | head -30
echo "===== SAID"; cut -c1-900 /tmp/lab/said.txt; echo "===== SERVER"; grep -E '" (4|5)[0-9][0-9] ' /tmp/lab-server.log | sort | uniq -c | head -20; echo "===== PICTURES"; python3 padpics.py
