#!/bin/bash
# An iPhone 17 of Apple's own, on a Mac of GitHub's (a standard runner: free on a public repository), with its own keyboard: harness/lab/type in it.
# What it says and its pictures come back in the log (PIC| lines; harness/lab/iphone/read.py puts them back together).
set -u; HERE="$(cd "$(dirname "$0")" && pwd)"; cd "$HERE"; export LAB_OUT=/tmp/lab; mkdir -p $LAB_OUT
xcodebuild -version | tr '\n' ' '; sw_vers -productVersion
( HOMEBREW_NO_AUTO_UPDATE=1 HOMEBREW_NO_INSTALL_CLEANUP=1 brew install -q xcodegen > /tmp/brew.txt 2>&1; python3 -m pip install -q --break-system-packages pillow > /tmp/pip.txt 2>&1; swiftc -O frames.swift -o /tmp/frames > /tmp/swiftc.txt 2>&1 ) & TOOLS=$!
defaults write com.apple.iphonesimulator ConnectHardwareKeyboard -bool false
xcodegen_and_build() { wait $TOOLS; xcodegen generate -q || cat /tmp/brew.txt; xcodebuild build-for-testing -project Lab.xcodeproj -scheme Lab -destination "generic/platform=iOS Simulator" -derivedDataPath /tmp/dd -quiet > /tmp/build.txt 2>&1 || { grep -E "error|fail" /tmp/build.txt | head -30; }; echo "built after ${SECONDS}s"; }
UDID=$(xcrun simctl list devices available -j | python3 -c "
import json,sys
d=json.load(sys.stdin)['devices']; a=[(k.split('iOS-')[-1],x['udid']) for k in d if 'iOS-26' in k for x in d[k] if x['name']=='iPhone 17']
a.sort(); print(a[-1][1]); print('iPhone 17, iOS', a[-1][0], file=sys.stderr)")
xcrun simctl boot "$UDID"; xcrun simctl bootstatus "$UDID" -b > /dev/null; echo "booted after ${SECONDS}s"
for d in com.apple.keyboard.preferences com.apple.Preferences; do for k in DidShowContinuousPathIntroduction DidShowGestureKeyboardIntroduction KeyboardDidShowProductivityTutorial; do xcrun simctl spawn "$UDID" defaults write $d $k -bool true; done; done
(cd ../type && exec python3 serve.py 8765 "$PWD") > /tmp/lab/said.txt 2>&1 & SERVE=$!
xcodegen_and_build; tail -3 /tmp/swiftc.txt
go() { TEST_RUNNER_LAB_OUT=/tmp/lab xcodebuild test-without-building -project Lab.xcodeproj -scheme Lab -destination "id=$UDID" -derivedDataPath /tmp/dd "$@" >> /tmp/test.txt 2>&1; echo "tested after ${SECONDS}s"; }
go -skip-testing:LabUITests/Typing/test9Film
xcrun simctl io "$UDID" recordVideo --codec=h264 --force /tmp/lab/film.mov > /tmp/film.txt 2>&1 & FILM=$!
for i in $(seq 60); do grep -q "ecording started" /tmp/film.txt 2>/dev/null && break; sleep 0.2; done; python3 -c "import time; print(time.time())" > /tmp/lab/film.at
go -only-testing:LabUITests/Typing/test9Film
kill -INT $FILM; sleep 5; kill $SERVE
grep -E "error:|Test Case.*(passed|failed)" /tmp/test.txt | cut -c1-300 | head -30
echo "===== SAID"; cut -c1-420 /tmp/lab/said.txt; echo "===== PICTURES"; python3 pictures.py
