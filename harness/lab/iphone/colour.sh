#!/bin/bash
# What the rainbow opens now, on Apple's own iPhone 17 (a standard Mac of GitHub's: free on a public repository). The pictures come back in the log (read.py).
set -u; cd "$(dirname "$0")"; export LAB_OUT=/tmp/lab; mkdir -p $LAB_OUT
( HOMEBREW_NO_AUTO_UPDATE=1 HOMEBREW_NO_INSTALL_CLEANUP=1 brew install -q xcodegen > /tmp/brew.txt 2>&1; python3 -m pip install -q --break-system-packages pillow > /tmp/pip.txt 2>&1 ) & TOOLS=$!
UDID=$(xcrun simctl list devices available -j | python3 -c "
import json,sys
d=json.load(sys.stdin)['devices']; a=[(k.split('iOS-')[-1],x['udid']) for k in d if 'iOS-26' in k for x in d[k] if x['name']=='iPhone 17']
a.sort(); print(a[-1][1]); print('iPhone 17, iOS', a[-1][0], file=sys.stderr)")
xcrun simctl boot "$UDID"; xcrun simctl bootstatus "$UDID" -b > /dev/null; echo "booted after ${SECONDS}s"
(cd ../colour && exec python3 -m http.server 8765) > /tmp/lab/said.txt 2>&1 & SERVE=$!
wait $TOOLS; xcodegen generate -q || cat /tmp/brew.txt
xcodebuild build-for-testing -project Lab.xcodeproj -scheme Lab -destination "generic/platform=iOS Simulator" -derivedDataPath /tmp/dd -quiet > /tmp/build.txt 2>&1 || grep -E "error|fail" /tmp/build.txt | head -30
echo "built after ${SECONDS}s"
for how in light dark; do xcrun simctl ui "$UDID" appearance $how; TEST_RUNNER_LAB_OUT=/tmp/lab TEST_RUNNER_LAB_MARK="-$how" xcodebuild test-without-building -project Lab.xcodeproj -scheme Lab -destination "id=$UDID" -derivedDataPath /tmp/dd -only-testing:LabUITests/Colour >> /tmp/test.txt 2>&1; echo "tested after ${SECONDS}s"; done
kill $SERVE; grep -E "error:|LAB |Test Case.*(passed|failed)" /tmp/test.txt | cut -c1-600 | head -20
python3 - <<'PY'
import base64, glob, io, os
from PIL import Image
f = sorted(glob.glob("/tmp/lab/a*.png"))
for i in range(0, len(f), 3):
    ims = [Image.open(p).convert("RGB") for p in f[i:i + 3]]; ims = [m.resize((603, round(m.height * 603 / m.width)), Image.LANCZOS) for m in ims]; s = Image.new("RGB", (611 * len(ims) - 8, max(m.height for m in ims)), "#777"); [s.paste(m, (611 * k, 0)) for k, m in enumerate(ims)]
    b = io.BytesIO(); s.save(b, "JPEG", quality=88); t = base64.b64encode(b.getvalue()).decode(); print("PICTURE iphone-" + "+".join(os.path.basename(p)[:-4] for p in f[i:i + 3])); [print("PIC|" + t[k:k + 3000]) for k in range(0, len(t), 3000)]; print("ENDPICTURE", flush=True)
PY
