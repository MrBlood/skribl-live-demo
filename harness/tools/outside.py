"""Every script and style blooby.app serves, beside this tree's own.
    python3 harness/tools/outside.py [REV]     (HEAD, unsaid)
Reads only what anybody can ask for."""
import sys, os, hashlib, subprocess, concurrent.futures as cf, urllib.request, gzip
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
REV = sys.argv[1] if len(sys.argv) > 1 else None
def names():
    out = subprocess.check_output(['git', '-C', ROOT, 'ls-tree', '-r', '--name-only', REV or 'HEAD'], text=True).split('\n')
    for n in out:
        if n.startswith('skribl/static/') and n.endswith(('.js', '.css')):
            yield n, '/static/skribl/' + n[len('skribl/static/'):]
        elif n.startswith('social/static/') and n.endswith(('.js', '.css')):
            yield n, '/social/static/' + n[len('social/static/'):]
def local(n):
    return subprocess.check_output(['git', '-C', ROOT, 'show', (REV or 'HEAD') + ':' + n])
from skribl.jsstrip import strip_bytes, strip_css_bytes
def fetch(u):
    req = urllib.request.Request('https://blooby.app' + u, headers={'User-Agent': 'curl/8'})
    for i in range(3):
        try:
            with urllib.request.urlopen(req, timeout=40) as r:
                b = r.read()
                if r.headers.get('Content-Encoding') == 'gzip': b = gzip.decompress(b)
                return r.status, b
        except urllib.error.HTTPError as e:
            return e.code, b''
        except Exception as e:
            err = e
    return repr(err), b''
def one(p):
    n, u = p
    src = local(n)
    st, b = fetch(u)
    forms = {hashlib.sha1(src).hexdigest()}
    try:
        forms.add(hashlib.sha1(strip_bytes(src, os.path.basename(n)) if n.endswith('.js') else strip_css_bytes(src)).hexdigest())
    except Exception as e:
        pass
    return n, st, hashlib.sha1(b).hexdigest() in forms, len(b), len(src)
import urllib.error
ps = list(names())
with cf.ThreadPoolExecutor(8) as ex:
    rs = list(ex.map(one, ps))
ok = [r for r in rs if r[2]]
print(len(ok), 'of', len(rs), 'are this tree\'s own')
for r in rs:
    if not r[2]: print('  NOT:', r)
