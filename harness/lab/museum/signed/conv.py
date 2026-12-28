"""The help drawer's own drawings, recorded in the real Pad, as [colour, [x, y, size, t, ...], kind] on 816 by 612."""
import json, sys
D = '/home/user/skribl-live-demo/skribl/static/help/demos/'
def conv(n, path=None):
    d = json.load(open(path or D + n + '.json')); S = []
    for p in d['frames'][0]['strokes']:
        if p.get('start') or not S: S.append([p['color'], [], 'water' if p.get('pen') == 'water' else 'pen'])
        S[-1][1] += [round(p['x'], 1), round(p['y'], 1), round(p['size'], 2), round(p['t'])]
    return S
if __name__ == '__main__':
    N = ['cat', 'pug', 'skull', 'footballer', 'snail', 'jellyfish', 'watercolor', 'pen', 'blooby-card', 'mirror', 'brushes', 'recolor', 'shape', 'text', 'eraser']
    out = {}
    for n in N:
        try: S = conv(n)
        except Exception as e: print(n, 'no', e); continue
        L = sum(((S_[1][i] - S_[1][i-4])**2 + (S_[1][i+1] - S_[1][i-3])**2) ** .5 for S_ in S for i in range(4, len(S_[1]), 4)); out[n] = S
        print(n, len(S), 'strokes', sum(len(s[1]) // 4 for s in S), 'points', round(L), 'long', S[-1][1][-1] / 1000, 's', 'water', sum(s[2] == 'water' for s in S))
    json.dump(out, open('all.json', 'w'))
