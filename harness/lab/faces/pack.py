"""The recordings as the page keeps them: placed in a circle a thousand wide, thinned to what a face shows, a line each."""
import glob, json, math, pathlib, people
HERE = pathlib.Path(__file__).resolve().parent
def lines(q, sq, frm):
    k = 1000 / sq[2]; out = []; cur = None
    for x, y, s, t, c, e, st in q:
        X, Y, W = (x / frm * 700 - sq[0]) * k, (y / frm * 700 - sq[1]) * k, s / frm * 700 * k
        if st or cur is None: cur = dict(c=c.lower(), e=e, p=[]); out.append(cur)
        cur['p'].append((X, Y, W, t))
    done = []
    for l in out:
        p = l['p']; keep = [p[0]]
        for a in p[1:-1]:
            if math.dist(a[:2], keep[-1][:2]) >= 5.5 or abs(a[2] - keep[-1][2]) > 3.5: keep.append(a)
        if len(p) > 1: keep.append(p[-1])
        d = dict(c=l['c'], p=[v for a in keep for v in (round(a[0]), round(a[1]), round(a[2], 1), round(a[3]))])
        if l['e']: d['e'] = 1
        far = [a for a in keep if math.dist(a[:2], (500, 500)) < 520 + a[2]]
        if far: done.append(d)      # what is all outside the circle is not kept
    return done
faces = {}
for n in ('juno', 'pug', 'cat', 'snail'):
    r = json.load(open(HERE/f'rec_{n}.json')); f = faces[n] = dict(base=lines(r['strokes'][:r['base']], people.ROOM[n], r['size'][0]), over=lines(r['strokes'][r['base']:], people.ROOM[n], r['size'][0]), gone=[])
pages = {}
for f in glob.glob(str(HERE/'rec_flip_*.json')):
    r = json.load(open(f))
    for i, q in r['pages'].items(): pages[int(i)] = lines(q, (0, 0, 700), r['size'][0])
faces['juno']['pages'] = [faces['juno']['base']] + [pages[i] for i in range(1, len(people.PAGES))]
for i, pg in enumerate(faces['juno']['pages'][1:]):      # (a page's own times are nobody's)
    for l in pg: l['p'] = [v if k % 4 != 3 else 0 for k, v in enumerate(l['p'])]
s = 'const FACES = ' + json.dumps(faces, separators=(',', ':')) + ';\nif (typeof window !== "undefined") window.FACES = FACES;\n'
(HERE/'page/faces.js').write_text(s); print(len(s), {n: [len(f['base']), len(f['over']), sum(len(l['p']) // 4 for l in f['base'])] for n, f in faces.items()})
