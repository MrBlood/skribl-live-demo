"""read.py LOG OUT: what a run said, and its pictures, from the job's log."""
import base64, os, re, sys
os.makedirs(sys.argv[2], exist_ok=True); name, buf = None, []
for l in open(sys.argv[1], encoding="utf-8", errors="replace"):
    l = re.sub(r"^\S+Z ", "", l.rstrip("\n"))
    if l.startswith("PICTURE "): name, buf = l.split()[1], []
    elif l.startswith("PIC|"): buf.append(l[4:])
    elif l.startswith("ENDPICTURE") and name: open(os.path.join(sys.argv[2], name + ".jpg"), "wb").write(base64.b64decode("".join(buf))); print("picture", name); name = None
    elif not name: print(l[:400])
