import re, sys
s = open('/tmp/claude-0/s/651654901693/scratchpad/leap/lit.py').read(); s = s[:s.index("CASES = [")]
s = s.replace("def one(kind, fig, him, room, under, ground='#0f1218'):", "def one(kind, fig, him, room, under, cut, ground='#0f1218'):").replace("body = rel > .24", "body = (rel > cut[0]) & (rel < cut[1]); feet = (rel > cut[1] + .02) & (rel < cut[2])").replace("round(float(np.percentile(k[body], 1)), 2), round(float(np.percentile(k[~body], 1)), 2)", "round(float(np.percentile(k[body], 1)), 1), round(float(np.percentile(k[feet], 5)), 1)")
exec(s)
def standing2(k):
    c = Image.new('RGBA', (620 * 2, 520 * 2), (0, 0, 0, 0))
    for n in ('body', 'smile', 'glad', 'rest', 'wave2', 'shoeL', 'shoeR'):
        x, y, w, h, u, v = P[n]; c.alpha_composite(sheet.crop((x, y, x + w, y + h)), (u * 2, v * 2))
    c = c.crop((400, 216, 1240, 1006)); return c.resize((round(c.width / 2 * k * S), round(c.height / 2 * k * S)), Image.LANCZOS), (372 - 200) * k, (496 - 108) * k
A, B = (.195, .88, 1.0), (.27, .76, .9)
CASES = [('home', standing2(.38), 156.6, 162, 34, A), ('posted', leaping(128, .86), 128, 118, 0, B), ('first', leaping(262, .98), 262, 280, 0, B), ('desk', leaping(168, .92), 168, 400, 0, B)]
if __name__ == '__main__':
    for soft in (.55, .62, .7):
        for mid in (.3, .36, .42):
            out = []
            for n, fig, him, room, under, cut in CASES:
                _, b, f = one((1, soft, mid, .9), fig, him, room, under, cut); out.append(f'{n} body {b} shoes {f}')
            print(soft, mid, ' | '.join(out))
