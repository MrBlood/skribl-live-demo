"""A whole song, for the whole-song mock (FUTURE.md 6bf): "Lights on the water", 40 bars at 100 beats
a minute, 1:39. Made of sums, so it is nobody's song but this file's: plucked strings (Karplus-Strong,
each within half a cent), a whistle, a bass, brushes and snaps, and voices on the chorus. Its parts:
intro 4 bars, verse 8, chorus 8, verse 8, chorus 8, outro 4. night.py is the drawing made for it.

    python3 harness/tools/art/night_song.py OUT      (numpy; about twenty seconds)

writes OUT/song.wav (44,100 a second, two voices) and OUT/parts.json, where each part begins. The app
does not use it yet."""
import json, pathlib, sys, time
import numpy as np
HERE = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '.').resolve()
SR, BPM = 44100, 100; B = 60 / BPM; BAR = 4 * B; BARS = 40; TAIL = 3.2
N = round(SR * (BARS * BAR + TAIL)); rng = np.random.default_rng(7)
hz = lambda m: 440.0 * 2 ** ((np.asarray(m, float) - 69) / 12)
bus = {k: np.zeros((N, 2)) for k in ("gtr", "gtr2", "bass", "drum", "air", "lead", "vox", "bell")}
def put(name, sig, beat, gain=1.0, pan=0.0, late=0.0):
    i = round((beat * B + late) * SR);
    if i < 0: sig = sig[-i:]; i = 0
    n = min(len(sig), N - i)
    if n <= 0: return
    l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    bus[name][i:i + n, 0] += sig[:n] * gain * l; bus[name][i:i + n, 1] += sig[:n] * gain * r
def T(sec): return np.arange(round(SR * sec)) / SR
def ends(x, a=0.003, z=0.03):
    n = len(x); k = np.arange(n); return x * np.minimum(1, k / max(1, a * SR)) * np.minimum(1, (n - k) / max(1, z * SR))
def band(x, lo, hi, soft=0.12):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR) + 1e-9
    g = 1 / (1 + (lo / f) ** (2 / soft * 0.5)) / (1 + (f / hi) ** (2 / soft * 0.5)); return np.fft.irfft(X * g, len(x))

# ---- strings: Karplus-Strong a period at a time (fractional period by reading between samples)
_K = {}
def string(m, sec, bright=0.55, vel=1.0, seed=0):
    key = (float(m), round(sec, 2), round(bright, 2), seed % 5)
    if key in _K: return _K[key] * vel
    r = np.random.default_rng(int(m * 100) + seed % 5); f = float(hz(m)); damp = 0.5 + 0.5 * bright; P = SR / f - (1 - damp); n = round(sec * SR); L = int(np.ceil(P)) + 2
    ex = r.standard_normal(L); ex = np.convolve(np.r_[ex, ex], np.ones(3) / 3, "same")[:L]              # the pick: soft, not a click
    pos = max(1, int(L * 0.17)); ex = ex - np.roll(ex, pos) * 0.9; ex -= ex.mean(); ex /= np.abs(ex).max()
    y = np.zeros(n + L); y[:L] = ex; loss = 0.9965 ** (110 / f * 2.2 + 0.25); i = L; whole = int(P); frac = P - whole
    step = whole - 1
    while i < n:
        j = np.arange(i, min(n, i + step)); a = y[j - whole] * (1 - frac) + y[j - whole - 1] * frac; b = y[j - whole - 1] * (1 - frac) + y[j - whole - 2] * frac
        y[j] = loss * (damp * a + (1 - damp) * b); i += step
    y = y[:n]; body = band(y, 70, 5200) + 0.55 * band(y, 95, 210) + 0.35 * band(y, 190, 420)
    body = ends(body / (np.abs(body).max() + 1e-9), 0.0015, min(0.12, sec / 3)); _K[key] = body; return body * vel
CH = {"C": [48, 52, 55, 62, 64], "G/B": [47, 50, 55, 62, 67], "Am7": [45, 52, 55, 60, 64], "Fmaj7": [41, 53, 57, 60, 64], "Gsus": [43, 50, 55, 60, 67], "G": [43, 50, 55, 59, 67],
      "F": [41, 53, 57, 60, 65], "Em7": [40, 52, 55, 59, 64], "C/E": [40, 52, 55, 60, 67], "Cend": [36, 48, 55, 64, 74]}
ROOT = {"C": 36, "G/B": 35, "Am7": 33, "Fmaj7": 29, "Gsus": 31, "G": 31, "F": 29, "Em7": 28, "C/E": 28, "Cend": 36}
V = ["C", "G/B", "Am7", "Fmaj7", "C", "G/B", "Fmaj7", "Gsus"]
SONG = ["C", "G/B", "Am7", "Fmaj7"] + V + ["F", "G", "Em7", "Am7", "F", "G", "C", "C/E"] + V + ["F", "G", "Em7", "Am7", "F", "G", "Am7", "G"] + ["F", "G", "C", "Cend"]
PART = [("Intro", 0, 4), ("Verse", 4, 8), ("Chorus", 12, 8), ("Verse", 20, 8), ("Chorus", 28, 8), ("Outro", 36, 4)]
part_of = lambda bar: next(i for i, (_, a, n) in enumerate(PART) if a <= bar < a + n)
hum = lambda s=0.006: float(rng.normal(0, s))                                                             # a hand is never exactly on it
# picking: thumb on 1 and 3 (and lightly on 2 and 4), fingers between
PICK = [(0, 0, .95), (.5, 3, .5), (1, 2, .55), (1.5, 4, .62), (2, 1, .75), (2.5, 3, .5), (3, 2, .55), (3.5, 4, .5)]
def pick(bar, ch, g=1.0, to="gtr", pan=-0.12):
    v = CH[ch]
    for k, (b, s, vel) in enumerate(PICK):
        put(to, string(v[s], 2.2, 0.62, vel * (1 + hum(0.06)), bar + k), bar * 4 + b, 0.40 * g, pan, abs(hum(0.004)))
def strum(bar, ch, g=1.0, to="gtr2", pan=0.45, seed=0):
    v = CH[ch]
    for b, down, vel in ((0, 1, .95), (1, 1, .6), (1.5, 0, .5), (2.5, 0, .7), (3, 1, .62), (3.5, 0, .55)):
        order = v if down else v[::-1][:4]; gap = 0.011 if down else 0.008
        for k, m in enumerate(order):
            put(to, string(m, 1.5 if vel > .6 else 0.9, 0.72, vel * (1 - 0.05 * k), bar + seed + k), bar * 4 + b, 0.20 * g, pan, k * gap + abs(hum(0.003)))
def bassn(m, beats, vel=1.0):
    t = T(beats * B); f = float(hz(m)); e = np.exp(-1.5 * t) * 0.75 + 0.25 * np.exp(-0.4 * t)
    s = np.sin(2 * np.pi * f * t) + 0.42 * np.sin(4 * np.pi * f * t + .3) * np.exp(-3 * t) + 0.18 * np.sin(6 * np.pi * f * t) * np.exp(-6 * t); return ends(np.tanh(1.3 * s * e) * vel, 0.006, 0.05)
def kick(v=1.0): t = T(0.34); return ends(np.sin(2 * np.pi * (52 * t + 70 * (1 - np.exp(-t * 34)) / 34)) * np.exp(-10 * t) * v, 0.002, 0.05)
def noise(sec): return rng.standard_normal(round(SR * sec))
def snap(): x = band(noise(0.16), 1500, 4200) * np.exp(-46 * T(0.16)); return ends(x / np.abs(x).max(), 0.001)
def clap():
    t = T(0.24); e = sum(np.where(t >= d, np.exp(-(t - d) * k), 0) for d, k in ((0, 160), (.011, 150), (.023, 30))); x = band(noise(0.24), 900, 5200) * e; return ends(x / np.abs(x).max(), 0.001)
def brush(): t = T(0.26); x = band(noise(0.26), 700, 7000) * np.exp(-17 * t) + 0.5 * np.sin(2 * np.pi * 190 * t) * np.exp(-26 * t); return ends(x / np.abs(x).max(), 0.002)
def shake(up): t = T(0.09); x = band(noise(0.09), 5200, 12500) * (np.minimum(1, t / 0.022) * np.exp(-44 * np.maximum(0, t - 0.018)) if up else np.exp(-58 * t)); return ends(x / np.abs(x).max(), 0.003, 0.01)
def crash(): t = T(2.6); x = band(noise(2.6), 3600, 13000) * np.exp(-1.9 * t); return ends(x / np.abs(x).max(), 0.004, 0.3)
def swell(beats): t = T(beats * B); x = band(noise(beats * B), 2600, 11000) * (t / t[-1]) ** 3; return ends(x / np.abs(x).max(), 0.05, 0.03)

# ---- lines sung or whistled: one breath over many notes, gliding from each to the next
def line(notes, total, glide=0.055, vib=(5.4, 0.13), kind="whistle"):
    n = round(total * B * SR) + round(0.35 * SR); p = np.zeros(n); e = np.zeros(n); t = np.arange(n) / SR; vb = np.zeros(n); last = None
    for b, m, d in notes:
        i, j = round(b * B * SR), min(n, round((b + d) * B * SR)); p[i:j] = m
        if last is not None:
            k = min(round(glide * SR), j - i); u = np.linspace(0, 1, k); p[i:i + k] = last + (m - last) * (0.5 - 0.5 * np.cos(np.pi * u))
        last = m; q = np.arange(j - i) / SR; dur = (j - i) / SR
        e[i:j] = np.minimum(1, q / 0.045) * (0.78 + 0.22 * np.exp(-3 * q)) * np.minimum(1, (dur - q) / 0.06 + 0.35)
        vb[i:j] = np.clip((q - 0.20) / 0.35, 0, 1)
    if last is None: return p
    k = np.flatnonzero(p);
    for a in range(1, 2): pass
    hold = np.maximum.accumulate(np.where(p > 0, np.arange(n), 0)); p = p[hold]; p[p == 0] = notes[0][1]
    e = np.convolve(e, np.hanning(round(0.03 * SR)) / np.hanning(round(0.03 * SR)).sum(), "same")
    f = hz(p + vb * vib[1] * np.sin(2 * np.pi * vib[0] * t) + 0.03 * np.sin(2 * np.pi * 0.7 * t)); ph = 2 * np.pi * np.cumsum(f) / SR
    if kind == "whistle":
        air = band(rng.standard_normal(n), 900, 5000); return (np.sin(ph) + 0.05 * np.sin(2 * ph + .4) + 0.018 * np.sin(3 * ph)) * e + 0.020 * air * e
    s = np.zeros(n)                                                                                       # a voice: partials shaped by an open "oo-ah"
    for h in range(1, 15):
        fh = f * h; g = 0.10 + 1.0 * np.exp(-((fh - 520) / 260) ** 2) + 0.62 * np.exp(-((fh - 980) / 260) ** 2) + 0.20 * np.exp(-((fh - 2700) / 420) ** 2)
        s += g / h ** 0.75 * np.sin(h * ph + h * h * 0.7) * (fh < 7000)
    return s / 1.7 * e + 0.012 * band(rng.standard_normal(n), 1800, 7000) * e
def bell(m, sec=2.2):
    t = T(sec); f = float(hz(m)); return ends(np.exp(-2.4 * t) * np.sin(2 * np.pi * f * t) + 0.30 * np.exp(-5 * t) * np.sin(2 * np.pi * 2.76 * f * t + .5) + 0.10 * np.exp(-14 * t) * np.sin(2 * np.pi * 5.4 * f * t), 0.002, 0.3)

VERSE = [[(0, 76, 1), (1, 79, .5), (1.5, 79, 1), (2.5, 76, .5), (3, 74, 1)], [(0, 74, 1.5), (1.5, 71, .5), (2, 74, 1.8)], [(0, 72, 1), (1, 76, .5), (1.5, 76, 1), (2.5, 74, .5), (3, 72, 1)], [(0, 69, 1.5), (1.5, 72, .5), (2, 72, 1.8)],
         [(0, 76, 1), (1, 79, .5), (1.5, 79, 1), (2.5, 81, .5), (3, 79, 1)], [(0, 74, 1.5), (1.5, 76, .5), (2, 74, 1), (3, 71, 1)], [(0, 72, 1), (1, 74, .5), (1.5, 76, 1), (2.5, 72, .5), (3, 69, 1)], [(0, 74, 2.8)]]
HOOK = [[(0, 81, 1.5), (1.5, 79, .5), (2, 81, 1), (3, 84, 1)], [(0, 83, 1.5), (1.5, 79, .5), (2, 74, 1.9)], [(0, 79, 1.5), (1.5, 76, .5), (2, 79, 1), (3, 83, 1)], [(0, 81, 1.5), (1.5, 76, .5), (2, 72, 1.9)],
        [(0, 81, 1.5), (1.5, 79, .5), (2, 81, 1), (3, 84, 1)], [(0, 86, 1.5), (1.5, 83, .5), (2, 79, 1), (3, 81, .5), (3.5, 83, .5)]]
HOOK1 = HOOK + [[(0, 84, 3.4)], [(2, 79, .5), (2.5, 76, .5), (3, 74, 1)]]
HOOK2 = HOOK + [[(0, 84, 2), (2, 83, 1), (3, 81, 1)], [(0, 79, 2), (2, 81, 1), (3, 83, .9)]]
OUT = [[(0, 81, 2), (2, 79, 1), (3, 76, 1)], [(0, 74, 2), (2, 76, 1), (3, 71, 1)], [(0, 76, 1), (1, 79, .5), (1.5, 79, 1), (2.5, 76, .5), (3, 74, 1)], [(0, 72, 3.6)]]
flat = lambda tune, up=0: [(b * 4 + x, m + up, d) for b, bar in enumerate(tune) for x, m, d in bar]
def below(tune):                                                                                          # a third under it, in C
    S = [0, 2, 4, 5, 7, 9, 11]; out = []
    for b, m, d in flat(tune):
        o, pc = divmod(m, 12); k = min(range(7), key=lambda i: abs(S[i] - pc)) - 2; out.append((b, 12 * (o + (k < 0) * -1) + S[k % 7], d))
    return out

t0 = time.time()
for bar, ch in enumerate(SONG):
    p = part_of(bar); name, a, n = PART[p]; at = bar * 4; k = bar - a; chorus = name == "Chorus"; r = ROOT[ch]
    if bar == BARS - 1:                                                                                   # the last chord, rolled and left to ring
        for i, m in enumerate(CH["Cend"]): put("gtr", string(m, 5.4, 0.6, 0.9 - 0.06 * i, i), at, 0.5, -0.1 + 0.1 * i, 0.045 * i)
        put("bass", bassn(36, 7, .9), at, 0.30); put("bell", bell(84, 4), at, 0.10, .2, 0.23); put("bell", bell(91, 4), at, 0.06, -.2, 0.34); continue
    pick(bar, ch, 0.86 if chorus else 1.0)
    if ch == "Gsus": put("gtr", string(59, 1.6, .6, .6, bar), at + 3, 0.34, -0.12)
    if chorus: strum(bar, ch, 1.0, "gtr2", 0.62, 0); strum(bar, ch, 0.86, "gtr2", -0.62, 3)
    # bass
    if chorus:
        for b, m, d, v in ((0, r, 1.4, 1), (1.5, r, .5, .7), (2, r + 12, .9, .75), (3, r + 7, .9, .8)): put("bass", bassn(m + (12 if m < 31 else 0), d, v), at + b, 0.36)
    elif p == 3 or (p == 1 and k >= 4):
        for b, m, d, v in ((0, r, 1.9, .95), (2, r + 7, 1.8, .7)): put("bass", bassn(m + (12 if m < 31 else 0), d, v), at + b, 0.32)
    # hands and brushes
    if p == 1 and k >= 2 or p == 3:
        for b in (0, 2): put("drum", kick(.8), at + b, 0.30 if p == 3 or k >= 4 else 0.2)
        for b in (1, 3): put("drum", snap(), at + b, 0.12, 0.25, abs(hum(.004)))
    if p == 3:
        for i in range(8): put("drum", shake(i % 2), at + i / 2, 0.050 if i % 2 else 0.034, -0.4)
    if chorus:
        for b, v in ((0, 1), (1.5, .55), (2, .85), (3.5, .45)): put("drum", kick(v), at + b, 0.46)
        for b in (1, 3): put("drum", brush(), at + b, 0.20, 0.05); put("drum", clap(), at + b, 0.12, -0.2, .004); put("drum", snap(), at + b, 0.06, 0.4)
        for i in range(8): put("drum", shake(i % 2), at + i / 2, 0.070 if i % 2 else 0.045, -0.45)
        if k == 0: put("drum", crash(), at, 0.085, 0.3)
        if k == 4: put("drum", crash(), at, 0.05, -0.3)
        for i, m in enumerate((CH[ch][3] + 12, CH[ch][4] + 12, CH[ch][2] + 24, CH[ch][4] + 12)): put("bell", bell(m, 1.2), at + i + .5, 0.030, (-.5, .5)[i % 2])
    if (p in (1, 3)) and k == n - 1:                                                                      # into the chorus
        put("air", swell(2), at + 2, 0.10, 0)
        for b, v in ((3, .5), (3.25, .6), (3.5, .75), (3.75, .95)): put("drum", brush(), at + b, 0.15 * v, 0.05)
    if chorus and k == n - 1:
        for b, v in ((3, .7), (3.5, .85)): put("drum", brush(), at + b, 0.12 * v)
put("lead", line(flat(VERSE), 32), 16, 0.115, 0.08); put("lead", line(flat(VERSE), 32), 80, 0.105, 0.08)
for b, m, d in flat(VERSE): put("bell", bell(m, 1.8), 80 + b, 0.055, -0.25)
for tune, at in ((HOOK1, 48), (HOOK2, 112)):
    put("vox", line(flat(tune, -12), 32, .07, (5.2, .17), "voice"), at, 0.150, -0.18); put("vox", line(flat(tune, -12), 32, .08, (4.8, .16), "voice"), at, 0.105, 0.34, .012)
    put("vox", line([(b, m - 12, d) for b, m, d in below(tune)], 32, .08, (5.0, .15), "voice"), at, 0.095, 0.55, .018); put("lead", line(flat(tune), 32), at, 0.060, 0.1)
    for b, m, d in flat(tune): put("bell", bell(m + 12, 1.4), at + b, 0.026, 0.4)
put("lead", line(flat(OUT), 16), 144, 0.110, 0.08)
for i, (b, m) in enumerate(((0, 76), (1, 79), (2, 74), (3, 72), (4, 74), (6, 79), (8, 72), (10, 76), (12, 69), (14, 72))): put("bell", bell(m + 12, 2.4), b, 0.040, (-.3, .3)[i % 2])

# ---- the room, and the desk
def room(x, sec=1.7, pre=0.021, tone=(260, 5600)):
    m = round(sec * SR); t = np.arange(m) / SR; ir = np.stack([band(rng.standard_normal(m), *tone) * np.exp(-3.9 * t / (sec * 0.62)) for _ in (0, 1)], 1); ir /= np.sqrt((ir ** 2).sum(0)); ir = np.r_[np.zeros((round(pre * SR), 2)), ir]
    n = 1 << int(np.ceil(np.log2(len(x) + len(ir)))); return np.fft.irfft(np.fft.rfft(x, n, axis=0) * np.fft.rfft(ir, n, axis=0), n, axis=0)[:len(x)]
SEND = {"gtr": .20, "gtr2": .16, "bass": 0, "drum": .14, "air": .3, "lead": .42, "vox": .40, "bell": .5}
LEVEL = {"gtr": 1.0, "gtr2": .92, "bass": 1.0, "drum": 1.0, "air": 1.0, "lead": 1.0, "vox": 1.0, "bell": 1.0}
dry = sum(bus[k] * LEVEL[k] for k in bus); wet = room(sum(bus[k] * SEND[k] for k in bus)); mix = dry + wet * 0.62
mix -= mix.mean(0); e = np.sqrt(np.convolve((mix ** 2).mean(1), np.ones(4410) / 4410, "same")); thr = 0.16                                    # one gentle hand on the fader
g = np.where(e > thr, (thr / np.maximum(e, 1e-9)) ** 0.38, 1.0); g = np.convolve(g, np.hanning(6001) / np.hanning(6001).sum(), "same"); mix *= g[:, None]
mix = mix / np.abs(mix).max() * 1.5; mix = np.tanh(mix) / np.tanh(1.5) * 0.89
k = np.arange(N); fade = np.minimum(1, (N - k) / (1.6 * SR)); mix *= (np.sin(np.pi / 2 * fade) ** 2)[:, None]
import wave
w = wave.open(str(HERE / "song.wav"), "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype("<i2").tobytes()); w.close()
json.dump({"bpm": BPM, "bar": 4, "beats": BARS * 4, "seconds": N / SR, "parts": [[n, a * BAR, (a + c) * BAR] for n, a, c in PART]}, open(HERE / "parts.json", "w"))
rms = lambda a, b: 20 * np.log10(np.sqrt((mix[round(a * SR):round(b * SR)] ** 2).mean()) + 1e-9)
print(f"{N / SR:.2f} s, made in {time.time() - t0:.0f} s; " + ", ".join(f"{n} {rms(a * BAR, (a + c) * BAR):.1f} dB" for n, a, c in PART)); print({k: round(float(np.abs(v).max()), 3) for k, v in bus.items()})
