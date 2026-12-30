#!/bin/bash
# "Where Blooby turns up", in Safari on Apple's own iPhone 17 (a standard Mac of GitHub's: free on a public repository), its words set a quarter larger as the owner's
# phone sets an artifact's. The pictures come back in the log (../iphone/read.py).
set -u; cd "$(dirname "$0")"; mkdir -p /tmp/lab; P=page
python3 -m pip install -q --break-system-packages pillow > /tmp/pip.txt 2>&1 & PIP=$!
python3 - "$P" <<'PY'
import sys
s = open(sys.argv[1] + "/index.html").read(); i = s.rindex("</body>")
open(sys.argv[1] + "/look.html", "w").write(s[:i] + """<script>
{ const q = new URLSearchParams(location.search), t = q.get('text'); if (t) document.documentElement.style.webkitTextSizeAdjust = document.body.style.webkitTextSizeAdjust = t + '%';
  const go = () => { if (!window.MOCK || !MOCK.live) return setTimeout(go, 100); if (q.get('at')) { const t0 = performance.now(); let n = 0; MOCK.show(+q.get('at')); const s = MOCK.live; if (q.get('live')) { const tick = () => { n++; requestAnimationFrame(tick); }; tick(); return setTimeout(() => { document.querySelector('.go').textContent = n + ' frames in ' + Math.round(performance.now() - t0) + ' ms'; fetch('/ready?' + q.get('n') + ' ').catch(() => {}); }, +q.get('ms')); } if (!s) return setTimeout(() => fetch('/ready?' + q.get('n') + ' ').catch(() => {}), 900); const f = s.tick.bind(s); s.tick = () => {}; setTimeout(async () => { s.again(); for (let k = 0; k < +(q.get('ms') || 2000); k += 10) { f(10); await 0; await new Promise((ok) => queueMicrotask(ok)); } fetch('/ready?' + q.get('n')).catch(() => {}); }, 700); } else setTimeout(() => fetch('/ready?' + q.get('n')).catch(() => {}), 3200); }; go(); }
</script>""" + s[i:])
PY
UDID=$(xcrun simctl list devices available -j | python3 -c "
import json,sys
d=json.load(sys.stdin)['devices']; a=[(k.split('iOS-')[-1],x['udid']) for k in d if 'iOS-26' in k for x in d[k] if x['name']=='iPhone 17']
a.sort(); print(a[-1][1]); print('iPhone 17, iOS', a[-1][0], file=sys.stderr)")
xcrun simctl boot "$UDID"; xcrun simctl bootstatus "$UDID" -b > /dev/null; echo "booted after ${SECONDS}s"
(cd "$P" && exec python3 -m http.server 8765) > /tmp/lab/said.txt 2>&1 & SERVE=$!
sleep 1; n=0
shot() { n=$((n + 1)); [ -n "${3:-}" ] && xcrun simctl ui "$UDID" appearance "$3"; xcrun simctl openurl "$UDID" "http://localhost:8765/look.html?n=$n&$2" || { sleep 5; xcrun simctl openurl "$UDID" "http://localhost:8765/look.html?n=$n&$2"; }
  for i in $(seq 40); do grep -qE "ready\?$n( |%20)" /tmp/lab/said.txt && break; sleep 1; done; sleep 1.5; [ "$1" = - ] || { xcrun simctl io "$UDID" screenshot "/tmp/lab/$1.png" > /dev/null 2>&1; echo "$1 after ${SECONDS}s"; }; }      # (the first only wakes Safari up, and its first-time sheets)
if [ "${1:-}" = live ]; then      # (in real time, as somebody sees it: and how many frames there were)
  shot - "text=124" light; shot a1 "text=124&at=6&live=1&ms=2600" light; shot a2 "text=124&at=6&live=1&ms=4400" light; shot a3 "text=124&at=5&live=1&ms=5200" light; shot a4 "text=124&at=7&live=1&ms=2400" dark
else
shot - "text=124" light; shot a0 "text=124" light; shot a1 "text=124&at=0&ms=1250" light; shot a2 "text=124&at=1&ms=3950" light; shot a3 "text=124&at=2&ms=900" light; shot b4 "text=124&at=3&ms=1600" light; shot b5 "text=124&at=4&ms=1900" light; shot b6 "text=124&at=5&ms=4650" light; shot b7 "text=124&at=6&ms=2200" light
shot c1 "text=124&at=7&ms=1550" light; shot c2 "text=124&at=8" light; shot c3 "text=124&at=0&ms=1250" dark; shot c4 "text=124&at=2&ms=900" dark; shot d5 "text=124&at=5&ms=2900" dark; shot d6 "text=124&at=7&ms=1550" dark; shot d7 "text=124&at=8" dark; shot d8 "text=124" dark
fi
kill $SERVE; wait $PIP; grep -v "GET /look\|GET /ready\|\" 200\|\" 304" /tmp/lab/said.txt | head; python3 - <<'PY'
import base64, glob, io, os
from PIL import Image
f = sorted(glob.glob("/tmp/lab/*.png"))
for i in range(0, len(f), 4):
    ims = [Image.open(p).convert("RGB") for p in f[i:i + 4]]; ims = [m.resize((480, round(m.height * 480 / m.width)), Image.LANCZOS) for m in ims]; s = Image.new("RGB", (486 * len(ims), max(m.height for m in ims)), "#777"); [s.paste(m, (486 * k, 0)) for k, m in enumerate(ims)]
    b = io.BytesIO(); s.save(b, "JPEG", quality=84); t = base64.b64encode(b.getvalue()).decode(); print("PICTURE iphone-" + "+".join(os.path.basename(p)[:-4] for p in f[i:i + 4])); [print("PIC|" + t[k:k + 3000]) for k in range(0, len(t), 3000)]; print("ENDPICTURE", flush=True)
PY
