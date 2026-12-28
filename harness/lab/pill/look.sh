#!/bin/bash
# The pill's page, in Safari on Apple's own iPhone 17 (a standard Mac of GitHub's: free on a public repository), its words set a quarter larger as the owner's phone sets
# an artifact's; and what a finger does, asked of the page itself. The pictures come back in the log (../iphone/read.py).
set -u; cd "$(dirname "$0")"; mkdir -p /tmp/lab; P=page
python3 -m pip install -q --break-system-packages pillow > /tmp/pip.txt 2>&1 & PIP=$!
python3 - "$P" <<'PY'
import sys
s = open(sys.argv[1] + "/index.html").read(); i = s.rindex("</body>")
open(sys.argv[1] + "/look.html", "w").write(s[:i] + """<script>
{ const q = new URLSearchParams(location.search), t = q.get('text'); if (t) document.documentElement.style.webkitTextSizeAdjust = document.body.style.webkitTextSizeAdjust = t + '%';
  setTimeout(() => { if (q.get('ed')) document.querySelector(`#ed [data-v=${q.get('ed')}]`).click(); if (q.get('th')) document.querySelector(`#th [data-v=${q.get('th')}]`).click(); if (q.get('to')) SkriblSides.turn(q.get('to')); if (q.get('half')) { const S = SkriblSides.push('bloob'); S.at(.4); document.querySelector('.sp-card').style.transform = 'translateX(40%)'; document.querySelector('.sp-said').style.transform = 'translateX(-20%)'; }
    const e = document.querySelector(q.get('see') || '.ph'); scrollTo(0, e.getBoundingClientRect().top + scrollY - 66); }, 900); }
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
  for i in $(seq 60); do grep -q "n=$n&" /tmp/lab/said.txt && break; sleep 1; done; sleep 7; [ "$1" = - ] || { xcrun simctl io "$UDID" screenshot "/tmp/lab/$1.png" > /dev/null 2>&1; echo "$1 after ${SECONDS}s"; }; }      # (the first only wakes Safari up, and its first-time sheets)
shot - "text=124" light; shot a1 "text=124" light; shot a2 "text=124&to=bloob" light; shot a3 "text=124&half=1" light; shot b4 "text=124" dark; shot b5 "text=124&ed=flip&to=bloob" dark; shot b6 "text=124&see=.bars" dark
kill $SERVE; wait $PIP; python3 - <<'PY'
import base64, glob, io, os
from PIL import Image
f = sorted(glob.glob("/tmp/lab/*.png"))
def out(im, name): b = io.BytesIO(); im.save(b, "JPEG", quality=86); t = base64.b64encode(b.getvalue()).decode(); print("PICTURE iphone-" + name); [print("PIC|" + t[k:k + 3000]) for k in range(0, len(t), 3000)]; print("ENDPICTURE", flush=True)
for i in range(0, len(f), 3):
    ims = [Image.open(p).convert("RGB") for p in f[i:i + 3]]; ims = [m.resize((603, round(m.height * 603 / m.width)), Image.LANCZOS) for m in ims]; s = Image.new("RGB", (611 * len(ims) - 8, max(m.height for m in ims)), "#777"); [s.paste(m, (611 * k, 0)) for k, m in enumerate(ims)]; out(s, "+".join(os.path.basename(p)[:-4] for p in f[i:i + 3]))
ims = [Image.open(p).convert("RGB") for p in f[:5]]; W = ims[0].width; s = Image.new("RGB", (W, 5 * 250), "#777")      # (the bar itself, dot for dot)
for k, m in enumerate(ims): y = next((y for y in range(60, m.height - 400) if 0), None); s.paste(m.crop((0, 540, W, 780)), (0, k * 250))
out(s, "bars")
PY
