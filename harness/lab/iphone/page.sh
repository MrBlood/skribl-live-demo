#!/bin/bash
# ANY PAGE OF THE LAB'S on Apple's own iPhone 17, in Safari, pictured (a standard Mac of GitHub's: free on a public repository). The pictures come back in the log (read.py).
#   harness/lab/iphone/page.sh ../soft "" "?dark"        a folder, and what to put after its address for each picture; "dark:?x" is taken in dark
set -u; cd "$(dirname "$0")"; mkdir -p /tmp/lab; P=$1; shift
python3 -m pip install -q --break-system-packages pillow > /tmp/pip.txt 2>&1 & PIP=$!
UDID=$(xcrun simctl list devices available -j | python3 -c "
import json,sys
d=json.load(sys.stdin)['devices']; a=[(k.split('iOS-')[-1],x['udid']) for k in d if 'iOS-26' in k for x in d[k] if x['name']=='iPhone 17']
a.sort(); print(a[-1][1]); print('iPhone 17, iOS', a[-1][0], file=sys.stderr)")
xcrun simctl boot "$UDID"; xcrun simctl bootstatus "$UDID" -b > /dev/null; echo "booted after ${SECONDS}s"
(cd "$P" && exec python3 -m http.server 8765) > /tmp/lab/said.txt 2>&1 & SERVE=$!
sleep 1; n=0
shot() { n=$((n + 1)); local q="$2" how=light; [ "${q#dark:}" != "$q" ] && how=dark && q="${q#dark:}"; xcrun simctl ui "$UDID" appearance $how; local u="http://localhost:8765/index.html${q:-?}&n=$n"; xcrun simctl openurl "$UDID" "$u" || { sleep 5; xcrun simctl openurl "$UDID" "$u"; }
  for i in $(seq 60); do grep -q "n=$n" /tmp/lab/said.txt && break; sleep 1; done; sleep 7; [ "$1" = - ] || { xcrun simctl io "$UDID" screenshot "/tmp/lab/$1.png" > /dev/null 2>&1; echo "$1 after ${SECONDS}s"; }; }
shot - "${1:-}"; k=0; for q in "$@"; do k=$((k + 1)); shot "$(printf 'p%02d' $k)" "$q"; done
kill $SERVE; wait $PIP; python3 - <<'PY'
import base64, glob, io, os
from PIL import Image
f = sorted(glob.glob("/tmp/lab/p*.png"))
for i in range(0, len(f), 3):
    ims = [Image.open(p).convert("RGB") for p in f[i:i + 3]]; ims = [m.resize((603, round(m.height * 603 / m.width)), Image.LANCZOS) for m in ims]; s = Image.new("RGB", (611 * len(ims) - 8, max(m.height for m in ims)), "#777"); [s.paste(m, (611 * k, 0)) for k, m in enumerate(ims)]
    b = io.BytesIO(); s.save(b, "JPEG", quality=86); t = base64.b64encode(b.getvalue()).decode(); print("PICTURE iphone-" + "+".join(os.path.basename(p)[:-4] for p in f[i:i + 3])); [print("PIC|" + t[k:k + 3000]) for k in range(0, len(t), 3000)]; print("ENDPICTURE", flush=True)
PY
