#!/usr/bin/env python3
"""BLOOBY'S LETTERS: skribl/static/fonts/text-blooby.json, the Text tool's Blooby style (lib/textwrite.js).

    python3 harness/tools/make_blooby_letters.py [--base http://127.0.0.1:PORT] [--jobs 3] [--only abc] [OUT.json]
    python3 harness/tools/make_blooby_letters.py --sheet SHEET.png [--from FONT.json]

The owner, Dec 26, of six ready-made fonts: "I don't love any of those fonts. I want it to BE blooby." So no font is traced
here. Each letter is DRAWN THE WAY HE IS (flipworks.wave and blooby.py arm, which draw him): a broad marker that does not quite
reach the edge, then his ink down one side and down the other, never quite meeting at the crown; round ends, like his hands.
EVERY o IS HIM, in one of three moods from his own pictures (brand/blooby-pen, -cheer, -think). THE DOTS ARE PINK, inked round
as his hands are (the owner: "should the pink have outlines"); his cheek on his face is bare, as it is on him. "I love the letters."

A MARK IS A REAL STROKE (WORKING-AGREEMENTS): every line of every letter is then drawn through the real Pad with a pen's own
input (artdraw.py: a hand's speed, its pressure, its small tremor), and what is kept is what the Pad recorded, each point with
its time and its width. So Text writes him at the pace he was drawn, and no two of a letter's tries are the same.

THE FILE: {"v":1, "kind":"drawn", "name", "u", "x", "adv", "g": {ch: [try, ...]}}; a try is [advance, line, ...], a line
[ink, width, points]: ink "f" the marker (the pen's own colour as Text writes it), "k" his ink, "p" his pink; width in 1/u of a
capital's height; points delta-coded x, y, t, w (t in ms from the letter's first point, w a hundredth of that width). Drawn large
(SMALL), so timed as a small letter is: a hand takes about as long over a letter whatever its size.

NEEDS a venv with numpy, scipy, shapely and pillow beside the project's own (they shape the outline; nothing shipped uses them),
and the local server for the drawing itself. EVERY GAP A PERSON READS BY IS WIDER THAN THE INK THAT GOES INTO IT (the owner, of
the first c, m, s, w, K, M, N, S and W: "some of the letters don't look right"): look at --sheet after any change to a letter.
"""
import argparse
import json
import math
import random
import sys
import multiprocessing
from pathlib import Path

import numpy as np
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))

# ---- the letters, as he would draw them: a capital is 100 tall, y up --------------------------------------------------------
def cr(P, n=12):
    P = [np.array(p, float) for p in P]
    if len(P) == 2:
        a, b = P; m = (a+b)/2+np.array([-(b-a)[1], (b-a)[0]])*.02; return [((1-t)**2*a+2*(1-t)*t*m+t*t*b) for t in np.linspace(0, 1, 14)]
    Q = [2*P[0]-P[1]]+P+[2*P[-1]-P[-2]]; out = []
    for i in range(1, len(Q)-2):
        p0, p1, p2, p3 = Q[i-1:i+3]
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t**3))
    return out+[P[-1]]
def egg(cx, cy, w, h, n=60, a0=90):
    """His body: narrower at the crown, broad below (flipworks _bean)."""
    r = []
    for k in range(n+1):
        a = math.radians(a0)+2*math.pi*k/n; y = math.sin(a); r.append(np.array([cx+w*math.cos(a)*(1-.13*y), cy+h*y]))
    return r
L = lambda s: [tuple(float(v) for v in p.split(',')) for p in s.split()]
R = 11.4
def bowl(cx, cy, w=18.4, h=22.0): return ('ring', cx, cy, w, h)
D = lambda x, y, k=1: ('dot', x, y, k)
# EVERY GAP A PERSON READS BY IS WIDER THAN THE INK THAT GOES INTO IT: two limbs side by side stand 2R + the ink + a finger apart.
G = {
 'l': [L('14,89 12.6,50 15,12')], 'i': [L('14,56 13,34 15,12'), D(14.5, 93)], 'j': [L('25,56 25,18 21,-8 6,-15'), D(25, 93)],
 't': [L('22,85 21,46 24,17 38,12'), (L('6,61 41,62'), 9.6)], 'f': [L('44,82 32,91 22,77 22,45 22,12'), (L('6,53 40,54'), 9.6)],
 'h': [L('14,89 12.8,50 14,12'), L('14,35 24,57 39,60 50,46 50,12')], 'n': [L('14,61 13.4,36 14,12'), L('14,35 24,57 39,60 50,46 50,12')],
 'm': [(L('13,61 12.4,36 13,12'), 10), (L('13,37 22,57 35,60 46,46 46,12'), 10), (L('46,37 55,57 68,60 79,46 79,12'), 10)],
 'u': [L('13,61 13,34 20,15 35,13 48,30'), L('50,61 50,36 51,12')], 'r': [L('14,61 13.4,36 14,12'), (L('14,34 24,55 42,59'), 10.8)],
 'b': [L('14,89 12.8,50 14,15'), bowl(35, 34)], 'd': [L('54,89 55,50 54,12'), bowl(33, 34)], 'p': [L('14,61 13.4,20 14,-20'), bowl(35, 36)],
 'q': [L('54,61 54.4,20 54,-20'), bowl(33, 36)], 'g': [L('54,61 54.6,4 44,-16 19,-15'), bowl(33, 37.5)], 'a': [L('54,61 54.6,36 55,12'), bowl(33, 34)],
 'c': [(L('52,54 40,63.5 23,59 11.6,37 21,14 38,10 52,19'), 10.2)], 'e': [(L('15,37.5 52,38'), 5.8), (L('53,40 50,57 33,66 16,57 11.6,36 20,14.5 37,9.4 53,14.5'), 9.3)],
 'o': [('him', 33, 35.5, 31, 38)], 's': [(L('46,59 34,67.5 18,64 12.5,51 27,39.5 43,28 41.5,13.5 26,8 9.5,17'), 8.3)],
 'k': [L('14,89 12.8,50 14,12'), (L('19,35 50,62'), 10.4), (L('29,42 52,12'), 10.4)], 'v': [(L('11,62 31,13'), 10.6), (L('31,13 51,62'), 10.6)],
 'w': [(L('10,62 27,12'), 9.6), (L('27,12 46,52'), 9.6), (L('46,52 65,12'), 9.6), (L('65,12 82,62'), 9.6)], 'x': [(L('11,62 53,12'), 10.4), (L('53,62 10,12'), 10.4)],
 'y': [(L('12,62 15,40 29,28 47,36'), 10.8), (L('52,62 50,16 38,-13 16,-17'), 10.8)], 'z': [(L('12,62 51,62'), 9.8), (L('51,62 13,12'), 9.8), (L('13,11 53,11'), 9.8)],
 'A': [(L('11,12 40,88'), 10.6), (L('40,88 69,12'), 10.6), (L('24,33 56,33'), 8)], 'B': [L('14,88 13,50 14,12'), (L('14,88 40,88 51,71 39,54 16,53'), 10.6), (L('16,53 44,53 59,33 45,13 14,12'), 10.8)],
 'C': [L('65,73 50,89 26,84 12.6,50 26,16 50,11 66,27')], 'D': [L('14,88 13,50 14,12'), L('14,88 44,85 63,50 44,14 14,12')],
 'E': [L('14,88 13,50 14,12'), (L('14,89 53,90'), 10.4), (L('14,51 46,51'), 9.8), (L('14,11 55,10'), 10.4)], 'F': [L('14,88 13,50 14,12'), (L('14,89 53,90'), 10.4), (L('14,49 45,49'), 10)],
 'G': [L('65,74 50,89 26,84 12.6,50 26,16 50,11 66,22 66,40'), (L('46,42 66,42'), 9.6)], 'H': [L('14,89 13,50 14,12'), L('63,89 64,50 63,12'), (L('14,51 63,51'), 10.6)],
 'I': [L('14,89 12.8,50 15,12')], 'J': [L('50,89 50.6,36 38,13 13,20')], 'K': [L('14,89 13,50 14,12'), (L('20,42 58,89'), 10.8), (L('33,55 62,12'), 10.8)], 'L': [L('14,89 13,50 14,13'), L('14,12 54,11')],
 'M': [(L('12,12 16,88'), 10.6), (L('16,88 48,36'), 10.6), (L('48,36 80,88'), 10.6), (L('80,88 84,12'), 10.6)], 'N': [L('14,12 14,88'), (L('14,88 66,12'), 10.8), L('66,12 66,88')], 'O': [('him', 42, 50, 40, 52)],
 'P': [L('14,88 13,50 14,12'), L('14,88 45,87 58,67 45,47 14,46')], 'Q': [('ring', 44, 50, 31, 39), (L('50,30 74,8'), 10)], 'R': [L('14,88 13,50 14,12'), L('14,88 45,87 57,69 45,51 14,50'), (L('36,50 62,12'), 10.8)],
 'S': [(L('60,73 46,89.5 24,87 12.4,71 25,56.5 46,45 58,28 46,11.5 24,10 11,23'), 11)], 'T': [L('9,88 69,89'), L('39,88 39,12')], 'U': [L('14,89 13.6,38 27,14 50,14 64,38 64,89')],
 'V': [L('11,89 39,13'), L('39,13 67,89')], 'W': [(L('10,89 30,12'), 10.8), (L('30,12 52,68'), 10.8), (L('52,68 74,12'), 10.8), (L('74,12 94,89'), 10.8)], 'X': [L('12,88 65,12'), L('65,88 11,12')],
 'Y': [L('11,89 39,48'), L('67,89 39,48'), L('39,48 39,12')], 'Z': [(L('12,88 63,88'), 10.8), (L('63,88 14,13'), 10.8), (L('14,12 66,12'), 10.8)],
 '0': [('ring', 40, 50, 28, 38.5)], '1': [L('9,70 29,88'), L('29,88 29,12')], '2': [L('14,70 27,88 49,85 55,66 37,40 15,14'), L('15,12 60,12')],
 '3': [(L('13,78 31,90 53,80 50,59 32,52'), 10.8), (L('32,52 55,46 58,24 37,10 12,20'), 10.8)], '4': [(L('46,89 11,37'), 10), (L('11,34 74,34'), 9.6), (L('57,64 57,12'), 10.2)], '5': [(L('54,88 19,88'), 10.6), (L('19,88 16,55'), 10.6), (L('16,55 40,61 58,39 47,14 13,16'), 10.6)],
 '6': [(L('50,88 26,71 13.5,40'), 10.8), ('ring', 37, 34, 22.5, 22.5)], '7': [L('12,88 59,88'), L('59,88 28,12')], '8': [('ring', 37, 70, 17.4, 18.5), ('ring', 37, 31.5, 22, 20.5)], '9': [(L('60,60 54,29 31,12'), 10.8), ('ring', 37, 66, 22.5, 22.5)],
 '.': [D(13, 11, 1.05)], ',': [('comma', 14, 11)], '!': [L('16,89 14,66 15,47'), D(15.5, 11, 1.05)], '?': [(L('12.5,71 24,89 46,89 57,72 47,57 34,49 32,43'), 10.6), D(31.5, 11, 1.05)],
 "'": [('comma', 13, 88)], '’': [('comma', 13, 88)], '-': [(L('11,37 43,38'), 10)], '"': [('comma', 13, 88), ('comma', 38, 88)], ';': [D(14, 50), ('comma', 15, 11)],
 '(': [(L('33,97 14,72 11.5,44 17,17 34,-6'), 9)], ')': [(L('11,97 30,72 32.5,44 27,17 10,-6'), 9)], '/': [(L('10,2 46,96'), 9)],
 '+': [(L('34,64 34,18'), 9.4), (L('10,41 58,41'), 9.4)], '=': [(L('10,54 52,54'), 8.6), (L('10,27 52,27'), 8.6)], '*': [(L('30,92 30,50'), 7.4), (L('11,82 49,60'), 7.4), (L('49,82 11,60'), 7.4)],
 ':': [D(13, 11), D(13, 50)], '&': [(L('68,12 24,63 25,83 41,89 50,75 18,40 13,22 29,9 50,17 64,44'), 8.6)],
}
W_INK = 6.2
def noise(n, rnd, amp, turns=3.1):
    t = np.linspace(0, 1, n); a = np.zeros(n)
    for f, k in ((.8, 1), (1.5, .6), (2.3, .3)): a += k*np.sin(2*math.pi*(f*t*1.7+rnd.random()))
    return a*amp/2
def even(p, step=2.2):
    p = np.array(p); s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; n = max(3, int(s[-1]/step)); t = np.linspace(0, s[-1], n)
    return np.c_[np.interp(t, s, p[:, 0]), np.interp(t, s, p[:, 1])]
def wob(p, rnd, amp):
    p = even(p); d = np.gradient(p, axis=0); d /= (np.hypot(*d.T)[:, None]+1e-9); a = noise(len(p), rnd, amp)
    from scipy.ndimage import gaussian_filter1d
    q = p+np.c_[-d[:, 1], d[:, 0]]*a[:, None]
    return np.c_[gaussian_filter1d(q[:, 0], 1.1, mode='nearest'), gaussian_filter1d(q[:, 1], 1.1, mode='nearest')]
def stroke(kind, w, p, press=None):
    p = np.array(p); n = len(p); u = np.linspace(0, 1, n)
    m = np.interp(u, *zip(*press)) if press else np.ones(n)
    return [kind, round(w, 2), [v for q, k in zip(p, m) for v in (round(float(q[0]), 1), round(float(q[1]), 1), round(float(k), 2))]]
LEAN = [(0, .5), (.12, .78), (.72, 1.08), (1, .55)]        # how his outline is leaned on, crown to foot
def soft(p, sg):
    from scipy.ndimage import gaussian_filter1d
    return np.c_[gaussian_filter1d(p[:, 0], sg, mode='wrap'), gaussian_filter1d(p[:, 1], sg, mode='wrap')]
def ring_strokes(ring, rnd, inner=False):
    p = soft(even(ring, 1.2)[:-1], 1.1 if inner else 1.7); out = []
    if inner == 'dot':      # one turn of the pen, begun at the crown and run on a little past it, as his hands are
        i = int(np.argmax(p[:, 1]+.3*p[:, 0])); q = np.roll(p, -i, axis=0); q = np.r_[q, q[:6]+np.array([.5, .8])]; return [stroke('k', W_INK*.86, wob(q, rnd, .5), [(0, .6), (.3, 1), (.8, 1), (1, .55)])]
    if inner:
        i = int(np.argmax(p[:, 1])); q = np.roll(p, -i, axis=0); q = np.r_[q, q[:4]]; return [stroke('k', W_INK*.8, wob(q, rnd, .5), [(0, .7), (.5, 1), (1, .7)])]
    top = int(np.argmax(p[:, 1]-.12*p[:, 0])); q = np.roll(p, -top, axis=0); low = int(np.argmin(q[:, 1]+.05*q[:, 0]))
    a, b = q[:low+1], np.r_[q[low:], q[:1]][::-1]
    if a[len(a)//2][0] > b[len(b)//2][0]: a, b = b, a      # the left side first
    # the two sides pass each other a little at the foot, and leave a breath at the crown
    a = np.r_[a, b[-4:-1][::-1]] if len(b) > 8 else a; b = b[1:]
    return [stroke('k', W_INK, wob(a, rnd, 1.0), LEAN), stroke('k', W_INK, wob(b, rnd, 1.0), LEAN)]
def spiral(cx, cy, w, h, rnd, turns=4.2, n=80):
    e = []
    for k in range(n+1):
        u = k/n; a = math.radians(120)-2*math.pi*turns*u; f = 1-u**.95; e.append((cx+w*f*math.cos(a)*(1-.13*math.sin(a)*f), cy+h*f*math.sin(a)))
    return e
def glyph(ch, seed):
    rnd = random.Random(f'{ch}{seed}'); fills, shape, inks, late, x1 = [], [], [], [], 0
    for part in G[ch]:
        if part[0] in ('dot', 'comma'):
            x, y = part[1], part[2]; k = part[3] if part[0] == 'dot' else 1.05; w, h = 9.6*k, 10*k
            blob = Polygon(egg(x, y, w, h))
            if part[0] == 'comma':
                t = cr([(x+3.5, y-3), (x+4.5, y-12), (x-5, y-22)], 10); blob = unary_union([blob]+[Point(*q).buffer(5.6-3.4*n/len(t)) for n, q in enumerate(t)]).buffer(2).buffer(-2)
                late.append(stroke('p', 8.4, wob(cr([(x+3, y-2), (x+4, y-10), (x-3.4, y-19)], 8), rnd, .3), [(0, 1), (1, .5)]))
            late.append(stroke('p', 9.4*k, spiral(x+rnd.uniform(.2, .9), y-rnd.uniform(.2, .9), w-5*k, h-5*k, rnd, 1.7, 26), [(0, .85), (.2, 1), (1, 1)]))
            late += ring_strokes(np.array(blob.exterior.coords), rnd, 'dot')
            x1 = max(x1, x+w+2.5); continue
        if part[0] == 'him':
            _, cx, cy, w, h = part; e = egg(cx, cy, w, h); shape.append(Polygon(e)); k = w/31
            fills.append(stroke('f', 17*k, spiral(cx+rnd.uniform(.4, 1.1), cy-rnd.uniform(.9, 1.7), w-2.6-6.6*k, h-2.9-6.6*k, rnd), [(0, .8), (.1, 1), (1, 1)]))
            fx, fy = cx+.5*k+rnd.uniform(-1.6, 1.4), cy+7*k+rnd.uniform(-1, 1)
            # HIS MOODS, as his own pictures have them (brand/blooby-pen, -cheer, -think): himself; delighted; wondering.
            mood = seed % 3
            for s in (-1, 1):
                x0 = fx+s*8.6*k
                if mood == 1: late.append(stroke('k', 3.7*k, cr([(x0-4.6*k, fy-2.6*k), (x0-.2*k, fy+3.6*k), (x0+4.6*k, fy-2.2*k)], 7), [(0, .8), (.5, 1), (1, .7)]))
                else:
                    y0 = fy+(1.6*k if mood == 2 else 0); e2 = egg(x0+(1.6*k if mood == 2 else 0), y0, 3.1*k, 5.6*k, 18, 100); late.append(stroke('k', 3.7*k, wob(e2+e2[1:3], rnd, .2)))
            if mood == 1: m = [(fx-11*k, fy-11*k), (fx-7*k, fy-19*k), (fx+.5*k, fy-22*k), (fx+8*k, fy-18.5*k), (fx+11*k, fy-11.5*k)]
            elif mood == 2: m = [(fx-5*k, fy-16.8*k), (fx+1.4*k, fy-17.6*k), (fx+7.6*k, fy-15.2*k)]
            else: m = [(fx-9*k, fy-14*k), (fx-.5*k, fy-19.5*k), (fx+9*k, fy-14.5*k)]
            late.append(stroke('k', 3.4*k, cr(m, 7), [(0, .6), (.5, 1), (1, .6)]))
            bx, by = fx+15.2*k, fy-11*k; late.append(stroke('p', 4.6*k, cr([(bx-5*k, by+2.4*k), (bx+4*k, by+1*k), (bx-3*k, by-1.6*k), (bx+5*k, by-3*k)], 6)))
            continue
        if part[0] == 'ring': c, r = egg(*part[1:]), (11.2 if ch not in '08Q69' else (10.4 if ch == '8' else 11.4))
        else: c, r = (cr(part[0]), part[1]) if isinstance(part, tuple) and isinstance(part[0], list) else (cr(part), R)
        shape.append(LineString([tuple(q) for q in c]).buffer(r, 24)); d = np.array([rnd.uniform(.5, 1.5), rnd.uniform(-1.5, -.2)])
        fills.append(stroke('f', 2*r*.88, wob(np.array(c)+d, rnd, .7), [(0, .86), (.12, 1), (.9, 1), (1, .9)]))
    if shape:
        U = unary_union(shape).buffer(.7, 16).buffer(-.7, 16)
        for poly in (U.geoms if U.geom_type == 'MultiPolygon' else [U]):
            inks += ring_strokes(np.array(poly.exterior.coords), rnd)
            for i in poly.interiors:
                if Polygon(i).area > 9: inks += ring_strokes(np.array(i.coords), rnd, True)
        x1 = max(x1, U.bounds[2])
    tilt, dy = math.radians(rnd.uniform(-2.6, 2.6)), rnd.uniform(-2, 2.2); ca, sa = math.cos(tilt), math.sin(tilt); S = fills+inks+late
    for s in S:
        q = s[2]
        for i in range(0, len(q), 3): x, y = q[i]-x1/2, q[i+1]-30; q[i] = round(x*ca-y*sa+x1/2, 1); q[i+1] = round(x*sa+y*ca+30+dy, 1)
    return [round(x1+1.5, 1), S]

# ---- drawn through the real Pad --------------------------------------------------------------------------------------------
INKS = {"f": "#7c5cff", "k": "#1f1b2e", "p": "#ff6f91"}
K = 3.1                      # canvas px a unit: a capital is 310 tall there, near the most the Pad's paper gives it
U = 500                      # the file's units a capital
TRIES = dict({c: 2 for c in "abcdefghijklmnpqrstuvwxyzABCDEFGHIJKLMNPQRSTUVWXYZ!."}, o=3, O=3)      # (one of all the rest)
SMALL = 7.5                  # drawn this much larger than a hand writes, so this much slower: a letter takes a letter's time
PACE = {"f": 1.9, "k": 1.25, "p": 1.5}


def record(job):
    """Each (letter, try) of `job` drawn on the Pad with real pen input, and read back as the Pad kept it. (A process each: a
    pen's clock is waited on to the millisecond, and two in one process would wait on each other.)"""
    base, todo = job
    out = {}
    import artdraw
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1200, "height": 1000})
        pg.goto(base + "/skribl-pad", wait_until="load")
        pg.wait_for_timeout(1200)
        pg.evaluate("() => { if (window.SkriblHints) SkriblHints.hide(); authoredW = 816; authoredH = 612; if (typeof resizeCanvas === 'function') resizeCanvas(); }")
        lg = pg.evaluate("() => { const s = getCanvasLogicalSize(); return [s.width, s.height]; }")
        for ch, n in todo:
            adv, lines = glyph(ch, n)
            k = min(K, (lg[1] - 40) / 150, (lg[0] - 40) / (adv + 20))
            ox, oy = 30, 20 + 112 * k
            pg.evaluate("() => { resetAll(); }")
            strokes = []
            for ink, w, q in lines:
                pts = [(ox + q[i] * k, oy - q[i + 1] * k) for i in range(0, len(q), 3)]
                m = [q[i + 2] for i in range(0, len(q), 3)]
                us = np.linspace(0, 1, len(m))
                # (The press he leans with is asked of the pen; the Pad's own pressure curve turns it into a width.)
                lean = [(round(float(u), 3), float(np.interp(u, us, m)) / 1.1) for u in np.linspace(0, 1, 9)]
                strokes.append(artdraw.Stroke(pts[::2] + ([pts[-1]] if len(pts) % 2 == 0 else []), "form", INKS[ink], size=w * k * 1.12, peak=1.0,
                                              pace=PACE[ink], taper=(0.02, 0.03), weight=lean))
            before = pg.evaluate("() => strokeGroups.length")
            artdraw.draw(pg, strokes, seed=ord(ch) * 3 + n, tempo=1.0, pause_tempo=1.6)
            pg.wait_for_timeout(60)
            got = pg.evaluate("(n) => { let i = 0; const g = strokeGroups.slice(), out = []; g.forEach((c, j) => { if (j >= n) out.push(strokes.slice(i, i + c).map(p => [p.x, p.y, p.t, p.size])); i += c; }); return out; }", before)
            if len(got) != len(lines):
                raise SystemExit(f"{ch!r}: {len(lines)} lines drawn, {len(got)} kept")
            t0 = got[0][0][2]
            keep = [adv]
            for (ink, w, _), g in zip(lines, got):
                keep.append([ink, w, [[(x - ox) / k, (oy - y) / k, t - t0, s / k] for x, y, t, s in g]])
            out[(ch, n)] = keep
        b.close()
    return out


def thin(pts, gap):
    """Points at least `gap` apart, the first and the last kept, each with its own time."""
    out = [pts[0]]
    for p in pts[1:-1]:
        if math.hypot(p[0] - out[-1][0], p[1] - out[-1][1]) >= gap:
            out.append(p)
    return out + [pts[-1]]


def pack(out):
    g = {}
    for (ch, n), keep in sorted(out.items(), key=lambda kv: (kv[0][0], kv[0][1])):
        one = [round(keep[0] / 100 * U)]
        for ink, w, pts in keep[1:]:
            wide = max(p[3] for p in pts)
            q = [[round(x / 100 * U), round(y / 100 * U), round(t / SMALL), round(100 * s / wide)] for x, y, t, s in thin(pts, 12 if ink == "f" else 4.8 if w > 5 else 2.6)]
            flat, prev = [], [0, 0, 0, 0]
            for p in q:
                flat += [a - b for a, b in zip(p, prev)]
                prev = p
            one.append([ink, round(wide / 100 * U, 1), flat])
        g.setdefault(ch, []).append(one)
    return {"v": 1, "kind": "drawn", "name": "Blooby", "credit": "Blooby, drawn for Skribl", "u": U, "x": round(.72 * U), "adv": round(.32 * U), "g": g}


def sheet(font, path):
    from PIL import Image, ImageDraw
    F, k, col = font["g"], 2, {i: tuple(int(c[j:j + 2], 16) for j in (1, 3, 5)) for i, c in INKS.items()}
    rows, h, W = ["abcdefghi", "jklmnopqr", "stuvwxyz", "ABCDEFGH", "IJKLMNOP", "QRSTUVW", "XYZ 01234", "56789 .,!?", "\"'-:;&()/+=*#", "oooOOO"], 118, 1240
    im = Image.new("RGB", (W * k, int(len(rows) * h * 1.5 + 20) * k), (246, 242, 234)); d = ImageDraw.Draw(im); y = 6
    for row in rows:
        x, base, s, seen = 22, y + h * 1.12, h / font["u"], {}
        for ch in row:
            if ch == " " or ch not in F:
                x += 30; continue
            t = F[ch][seen.get(ch, 0) % len(F[ch])]; seen[ch] = seen.get(ch, 0) + 1
            for ink, w, q in t[1:]:
                p, pts = [0, 0, 0, 0], []
                for i in range(0, len(q), 4):
                    p = [a + b for a, b in zip(p, q[i:i + 4])]; pts.append(((x + p[0] * s) * k, (base - p[1] * s) * k, w * p[3] / 100 * s * k / 2))
                for a, b in zip(pts, pts[1:]):
                    n = max(1, int(max(abs(b[0] - a[0]), abs(b[1] - a[1])) / 1.3))
                    for m in range(n + 1):
                        X, Y, r = [a[j] + (b[j] - a[j]) * m / n for j in range(3)]; d.ellipse([X - r, Y - r, X + r, Y + r], fill=col[ink])
            x += t[0] * s + 6
        y += h * 1.5
    im.resize((W, im.size[1] // k), Image.LANCZOS).save(path)


def main():
    a = argparse.ArgumentParser(); a.add_argument("out", nargs="?", default=str(ROOT / "skribl/static/fonts/text-blooby.json"))
    a.add_argument("--base", default="http://127.0.0.1:5001"); a.add_argument("--jobs", type=int, default=3); a.add_argument("--only", default="")
    a.add_argument("--sheet"); a.add_argument("--from", dest="src"); o = a.parse_args()
    if o.sheet:
        sheet(json.load(open(o.src or o.out)), o.sheet); return
    todo = [(ch, n) for ch in G for n in range(TRIES.get(ch, 1)) if not o.only or ch in o.only]
    out, total = {}, len(todo)
    with multiprocessing.get_context("spawn").Pool(o.jobs) as pool:
        for got in pool.imap_unordered(record, [(o.base, todo[i::o.jobs]) for i in range(o.jobs)]):
            out.update(got)
    if len(out) != total:
        raise SystemExit(f"{len(out)} of {total} drawn")
    doc = pack(out); Path(o.out).write_text(json.dumps(doc, separators=(",", ":"), ensure_ascii=False) + "\n", encoding="utf-8")
    n = sum(len(l[2]) // 4 for t in doc["g"].values() for one in t for l in one[1:])
    print(len(doc["g"]), "letters,", total, "tries,", n, "points,", round(Path(o.out).stat().st_size / 1024), "KB")


if __name__ == "__main__":
    main()
