#!/bin/bash
# "Signed, on posts" in Safari on Apple's own iPhone 17, the page's words set a quarter larger as the owner's phone sets an artifact's; its pictures come back in the log (../../iphone/read.py).
set -u; cd "$(dirname "$0")"; mkdir -p /tmp/lab; P=page
python3 -m pip install -q --break-system-packages pillow > /tmp/pip.txt 2>&1 & PIP=$!
python3 - "$P" <<'PY'
import sys
s = open(sys.argv[1] + "/index.html").read(); s = s.replace("<script", "<script>localStorage.setItem('blooby-signed', JSON.stringify({ dark: /[?&]dark=1/.test(location.search) }))</script><script", 1); i = s.rindex("</body>")
open(sys.argv[1] + "/look.html", "w").write(s[:i] + """<script>
{ const q = new URLSearchParams(location.search), t = q.get('text'); if (t) document.documentElement.style.webkitTextSizeAdjust = document.body.style.webkitTextSizeAdjust = t + '%';
  const nap = (ms) => new Promise((ok) => setTimeout(ok, ms)), inside = () => { const f = document.querySelector('.phone iframe'); return f && f.contentDocument; };
  (async () => { while (!(window.HEARD && HEARD.some((m) => m.up))) await nap(100); await nap(900); const d = inside(), v = d.defaultView; if (t) d.documentElement.style.webkitTextSizeAdjust = d.body.style.webkitTextSizeAdjust = t + '%';
    if (q.get('sign')) { d.querySelector('.fp button').click(); await nap(900); const s = d.querySelector('[data-sign-strip]'), r = s.getBoundingClientRect(), ev = (k, x, y) => s.dispatchEvent(new v.PointerEvent(k, { pointerId: 1, pointerType: 'touch', isPrimary: true, button: 0, buttons: 1, bubbles: true, clientX: r.left + x, clientY: r.top + y }));
      for (const l of [[[40, 60], [150, 52]], [[92, 56], [82, 110], [74, 132], [96, 118], [120, 96], [112, 124], [128, 122], [150, 96], [144, 140], [132, 160], [150, 128], [190, 66], [182, 122], [206, 100], [226, 112], [250, 100], [296, 104]]]) { ev('pointerdown', ...l[0]); for (let i = 1; i < l.length; i++) for (let k = 1; k < 7; k++) { ev('pointermove', l[i - 1][0] + (l[i][0] - l[i - 1][0]) * k / 6, l[i - 1][1] + (l[i][1] - l[i - 1][1]) * k / 6); await nap(8); } ev('pointerup', ...l[l.length - 1]); } if (q.get('sign') === '2') { await nap(200); d.querySelector('[data-sign-keep]').click(); await nap(2400); } }
    const e = d.querySelector('.skribl-name'), p = e && e.nextElementSibling && e.nextElementSibling._skriblInline; if (q.get('end') && p) { p.seek(1e9); await nap(1600); } if (q.get('touch') && e) { e.click(); await nap(+q.get('touch')); }
    scrollTo(0, q.get('y') === 'p' ? document.querySelector('#phone').getBoundingClientRect().top + scrollY - 56 : 0); })(); }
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
  for i in $(seq 60); do grep -q "n=$n&" /tmp/lab/said.txt && break; sleep 1; done; sleep 9; [ "$1" = - ] || { xcrun simctl io "$UDID" screenshot "/tmp/lab/$1.png" > /dev/null 2>&1; echo "$1 after ${SECONDS}s"; }; }
shot - "text=124#home" light; shot a1 "text=124&sign=2#first" light; shot a2 "text=124&touch=700&y=p#home" light; shot a3 "text=124&touch=900&y=p#bare" light; shot b1 "text=124&touch=2400&y=p#bare" light; shot b2 "text=124&end=1&touch=2400&y=p#tall" light; shot b3 "text=124&end=1&y=p#full" light; shot c1 "text=124&dark=1&touch=2400&y=p#long" dark; shot c2 "text=124&dark=1&touch=2400&y=p#bare" dark; shot c3 "text=124&dark=1&end=1&touch=2400&y=p#photo" dark; shot d1 "text=124&dark=1&y=p#unsigned" dark; shot d2 "text=124&y=p#change" light; shot d3 "text=124#photo" light
kill $SERVE; wait $PIP; grep -c "GET /look" /tmp/lab/said.txt; grep -E '" (4|5)[0-9][0-9] ' /tmp/lab/said.txt | head; python3 - <<'PY'
import base64, glob, io, os
from PIL import Image
f = sorted(glob.glob("/tmp/lab/*.png"))
for i in range(0, len(f), 3):
    ims = [Image.open(p).convert("RGB") for p in f[i:i + 3]]; ims = [m.resize((603, round(m.height * 603 / m.width)), Image.LANCZOS) for m in ims]; s = Image.new("RGB", (611 * len(ims) - 8, max(m.height for m in ims)), "#777"); [s.paste(m, (611 * k, 0)) for k, m in enumerate(ims)]
    b = io.BytesIO(); s.save(b, "JPEG", quality=84); t = base64.b64encode(b.getvalue()).decode(); print("PICTURE iphone-" + "+".join(os.path.basename(p)[:-4] for p in f[i:i + 3])); [print("PIC|" + t[k:k + 3000]) for k in range(0, len(t), 3000)]; print("ENDPICTURE", flush=True)
PY
