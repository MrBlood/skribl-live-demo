#!/bin/bash
# "Two big menus, made small" in Safari on Apple's own iPhone 17, the page's words set a quarter larger as the owner's phone sets an artifact's; its pictures come back in the log (../iphone/read.py).
set -u; cd "$(dirname "$0")"; mkdir -p /tmp/lab; P=page
python3 -m pip install -q --break-system-packages pillow > /tmp/pip.txt 2>&1 & PIP=$!
python3 - "$P" <<'PY'
import sys
s = open(sys.argv[1] + "/index.html").read(); i = s.rindex("</body>")
open(sys.argv[1] + "/look.html", "w").write(s[:i] + """<script>
{ const q = new URLSearchParams(location.search), t = q.get('text'), nap = (ms) => new Promise((ok) => setTimeout(ok, ms)), on = () => [...document.querySelectorAll('.phone iframe')].filter((e) => e.style.display !== 'none')[0];
  const big = (d) => { d.documentElement.style.webkitTextSizeAdjust = d.body.style.webkitTextSizeAdjust = t + '%'; }; if (t) big(document);
  (async () => { DECK.go(+q.get('scene') || 0); if (q.get('way')) DECK.scene().show(q.get('way')); if (DECK.scene().ways) { while (!(on() && on().style.opacity === '1')) await nap(100); await nap(700); if (t) big(on().contentDocument);
    const AT = { watching: "a[href='/you/watching']", notifications: "a[href='/you/notifications']", posts: '[data-set=posts]', words: '[data-line=words]', wrap: '[data-line=wrap]', speed: '[data-line=speed]', tide: '[data-comes=tide]', paper: '[data-mode=paper]' };      // (named: an address with brackets in it is spelled another way by the time Safari has it)
    for (const x of (q.get('press') || '').split('.').filter(Boolean)) { const e = on().contentDocument.querySelector(AT[x]); if (e) e.click(); await nap(1700); if (t) big(on().contentDocument); } }
    scrollTo(0, q.get('y') === 'p' ? document.querySelector('.phone').getBoundingClientRect().top + scrollY - 58 + (+q.get('down') || 0) : (+q.get('down') || 0)); document.title = 'ready ' + q.get('n'); new Image().src = 'ready?n=' + q.get('n') + '&'; })(); }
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
  for i in $(seq 90); do grep -q "ready?n=$n&" /tmp/lab/said.txt && break; sleep 1; done; sleep 2; [ "$1" = - ] || { xcrun simctl io "$UDID" screenshot "/tmp/lab/$1.png" > /dev/null 2>&1; echo "$1 after ${SECONDS}s"; }; }
shot - "text=124" light
shot a1 "text=124&y=p" light; shot a2 "text=124&y=p&press=watching" light; shot a3 "text=124&y=p&press=notifications&down=100" light; shot a4 "text=124&y=p&way=b&press=posts" light
shot b1 "text=124&scene=1&y=p&down=120" light; shot b2 "text=124&scene=1&y=p&down=120&press=words.tide" light; shot b3 "text=124&scene=1&y=p&down=120&press=wrap.paper" light; shot b4 "text=124&scene=1&y=p&down=120&press=speed" light
shot c1 "text=124&dark=1&scene=1&y=p&down=120&press=words" dark; shot c2 "text=124&dark=1&y=p&press=watching" dark; shot c3 "text=124&dark=1&scene=3&down=420" dark; shot c4 "text=124&dark=1&scene=1&way=b&y=p&down=120" dark
kill $SERVE; wait $PIP; grep -E '" (4|5)[0-9][0-9] ' /tmp/lab/said.txt | grep -v "ready?" | sort | uniq -c | head; python3 - <<'PY'
import base64, glob, io, os
from PIL import Image
f = sorted(glob.glob("/tmp/lab/*.png"))
for i in range(0, len(f), 4):
    ims = [Image.open(p).convert("RGB") for p in f[i:i + 4]]; ims = [m.resize((520, round(m.height * 520 / m.width)), Image.LANCZOS) for m in ims]; s = Image.new("RGB", (528 * len(ims) - 8, max(m.height for m in ims)), "#777"); [s.paste(m, (528 * k, 0)) for k, m in enumerate(ims)]
    b = io.BytesIO(); s.save(b, "JPEG", quality=84); t = base64.b64encode(b.getvalue()).decode(); print("PICTURE iphone-" + "+".join(os.path.basename(p)[:-4] for p in f[i:i + 4])); [print("PIC|" + t[k:k + 3000]) for k in range(0, len(t), 3000)]; print("ENDPICTURE", flush=True)
PY
