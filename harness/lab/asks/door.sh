mkdir -p /tmp/door
python - <<'PY'
import re
t = open("harness/verify_bloobdoor.py").read()
# the pictures kept where a row of part 3 is red: as it came, as it is, and where they differ
t = t.replace("""                    gray = was["paper"]""", """                    if any(n > 12 for n, _ in off.values()):
                        for k_ in clips: was[k_].save(f"/tmp/door/{which}-{theme}-{where}-{k_}-was.png".replace(" ", "_")); now[k_].save(f"/tmp/door/{which}-{theme}-{where}-{k_}-now.png".replace(" ", "_"))
                    gray = was["paper"]""")
open("harness/x_door.py", "w").write(t)
PY
for i in $(seq 1 9); do rm -f /tmp/door/*; BLOOBDOOR_ONLY=3 timeout 200 python harness/x_door.py > /tmp/d$i.txt 2>&1; echo "go $i: exit $?"; grep -a "FAIL\]" /tmp/d$i.txt | cut -c1-500; for f in /tmp/door/*paper*.png; do [ -f "$f" ] && python harness/lab/asks/say.py "$f" "go$i-$(basename $f)"; done; done; true
