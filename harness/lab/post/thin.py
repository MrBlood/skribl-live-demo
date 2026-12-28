"""the words painted with all their points and with the few: how much of the ink is another's, at three pixels a point"""
import json, sys
TREE, FOLDER = sys.argv[1:3]; posts = sys.argv[3:]
from playwright.sync_api import sync_playwright
base = json.load(open(FOLDER + "/site.json"))["base"]
import sqlite3, glob
c = sqlite3.connect(glob.glob(FOLDER + "/**/*.db", recursive=True)[0])
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_context(bypass_csp=True).new_page(); pg.goto(base + "/explore"); pg.add_script_tag(content=open(TREE + "/skribl/static/lib/bloobwatch.js").read())
    for post in posts:
        sid = c.execute("select skribl_id from social_posts where public_id=?", (post,)).fetchone()[0]
        print(post, pg.evaluate("""async (sid) => { const d = await (await fetch('/s/' + sid + '/bloob.json')).json(), K = 4, H = Math.min(d.as.page[1], 700);
          const pic = (far) => { const L = SkriblBloobWatch.lay(d.as, far), c = document.createElement('canvas'); c.width = d.as.page[0] * K; c.height = H * K; const x = c.getContext('2d', { willReadFrequently: true }); x.scale(K, K);
            // (As the player draws them: each piece of a line by itself, at its own width.)
            x.lineCap = x.lineJoin = 'round'; L.strokes.forEach((s) => { x.strokeStyle = s.color; for (let i = 1; i < s.pts.length; i++) { const a = s.pts[i - 1], b = s.pts[i]; x.lineWidth = b.size; x.beginPath(); x.moveTo(a.x, a.y); x.lineTo(b.x + .01, b.y); x.stroke(); } });
            return [x.getImageData(0, 0, c.width, c.height).data, L.strokes.reduce((n, s) => n + s.pts.length, 0)]; };
          const [A, n] = pic(), [B, m] = pic(.11); let ink = 0, off = 0, far = 0; for (let i = 3; i < A.length; i += 4) { if (A[i] > 127) ink++; const e = Math.max(Math.abs(A[i] - B[i]), A[i] > 127 && B[i] > 127 ? Math.max(Math.abs(A[i - 1] - B[i - 1]), Math.abs(A[i - 2] - B[i - 2]), Math.abs(A[i - 3] - B[i - 3])) : 0); if (e > 127) off++; }
          return { all: n, few: m, ink, off, share: +(off / ink * 100).toFixed(3) + '%' }; }""", sid))
    b.close()
