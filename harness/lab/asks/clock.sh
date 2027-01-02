. harness/lab/asks/boot.sh
python - <<'PY'
t = open("harness/verify_fullfade.py").read()
a = t.index("    fx = post()\n    for name, go_in"); b = t.index("    short = post(rings=1)\n"); t = t[:a] + t[b:]
t = t.replace("    for finger in (True, False):\n        laps(b, short, finger)\n", "")
t = t.replace("    shown = shot()\n", "    shown = shot(); W_ = 'phone' if finger else 'desk'; shown.save(f'/tmp/c_{W_}_shown.png'); again = shot(); again.save(f'/tmp/c_{W_}_again.png'); print('the same picture twice, apart by', sum(1 for i in range(0, len(shown.tobytes()), 3) if sum(abs(x - y) for x, y in zip(shown.tobytes()[i:i+3], again.tobytes()[i:i+3])) > 30), box, pg.evaluate('() => [navigator.userAgent, devicePixelRatio]'))\n")
t = t.replace('visibility: hidden !important; }")\n', 'visibility: hidden !important; }"); no_head.save(f\'/tmp/c_{W_}_nohead.png\')\n')
open("harness/x_clock.py", "w").write(t)
PY
for i in 1 2 3; do python harness/x_clock.py > /tmp/c$i.txt 2>&1; echo "go $i: exit $?"; grep -a "same picture\|clear the words\|Error" /tmp/c$i.txt | cut -c1-900; done
for f in /tmp/c_phone_*.png; do python harness/lab/asks/say.py "$f" "$(basename $f)"; done; true
