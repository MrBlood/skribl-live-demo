"""DECISIONS.md left in conflict by a merge of main: both entries stay, main's first (it is there already), then this branch's."""
import re, sys
p = sys.argv[1]; s = open(p, encoding="utf-8").read()
def both(m): return m.group(2).rstrip("\n") + "\n\n" + m.group(1).lstrip("\n")
s, n = re.subn(r"<<<<<<< [^\n]*\n(.*?)=======\n(.*?)>>>>>>> [^\n]*\n", both, s, flags=re.S)
assert not re.search(r"^(<<<<<<<|=======$|>>>>>>>)", s, re.M); open(p, "w", encoding="utf-8").write(s); print("joined", n)
