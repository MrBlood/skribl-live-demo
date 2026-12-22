"""The jellyfish's tune: a slow waltz, eight bars at 75 beats a minute (19.2 s), for How it works'
Follow the music. Made of sums, so it is nobody's song but this file's.

    python3 harness/tools/art/jellyfish_tune.py      (numpy and ffmpeg)

FLAC, one channel at 22,050 a second: exact to the sample, where an mp3 carries a moment of
silence at its start that some browsers keep, and its beats would come that much late."""
import pathlib, subprocess
import numpy as np
OUT = pathlib.Path(__file__).resolve().parents[3] / "skribl" / "static" / "help" / "demos" / "jellyfish.flac"
SR, BPM = 44100, 75; B = 60 / BPM; BARS = 8; N = round(SR * B * 3 * BARS); rng = np.random.default_rng(11)
out = np.zeros((N, 2)); hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def put(sig, beat, gain=1.0, pan=0.0):
    i = round(beat * B * SR); n = len(sig); idx = (np.arange(n) + i) % N; l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    np.add.at(out[:, 0], idx, sig * gain * l); np.add.at(out[:, 1], idx, sig * gain * r)
def T(sec): return np.arange(round(SR * sec)) / SR
def soft(x, a=0.004, z=0.03): return x * np.minimum(1, np.arange(len(x)) / (a * SR)) * np.minimum(1, (len(x) - np.arange(len(x))) / (z * SR))
def glass(m, sec=3.0):       # a celesta under water: a round bell, a slow shiver in it
    t = T(sec); f = hz(m); v = 1 + 0.0016 * np.sin(2 * np.pi * 4.6 * t)
    return soft(np.exp(-1.7 * t) * np.sin(2 * np.pi * f * np.cumsum(v) / SR) + 0.22 * np.exp(-3.6 * t) * np.sin(2 * np.pi * 3.0 * f * t + .4) + 0.10 * np.exp(-12 * t) * np.sin(2 * np.pi * 6.2 * f * t), 0.003, 0.3)
def pad(notes, beats):
    t = T(beats * B + 1.4); s = 0
    for m in notes:
        for d in (-0.07, 0.06): f = hz(m + d); s = s + sum(np.sin(2 * np.pi * f * k * t + k * 1.3 + d * 40) / k ** 2.5 for k in range(1, 5))
    e = np.sin(np.pi / 2 * np.minimum(1, t / 0.9)) ** 2 * np.sin(np.pi / 2 * np.minimum(1, (t[-1] - t) / 1.4)) ** 2; return s * e / len(notes)
def bass(m, beats): t = T(beats * B); f = hz(m); return soft((np.sin(2 * np.pi * f * t) + 0.25 * np.sin(4 * np.pi * f * t)) * np.exp(-0.9 * t), 0.02, 0.12)
def pulse(): t = T(0.5); return soft(np.sin(2 * np.pi * (44 * t + 40 * (1 - np.exp(-t * 22)) / 22)) * np.exp(-6 * t), 0.003)
def bubble(f0): t = T(0.16); return soft(np.sin(2 * np.pi * (f0 * t + f0 * 3.2 * t * t)) * np.exp(-16 * t), 0.004)
def hush(sec=0.10):
    n = round(SR * sec); X = np.fft.rfft(rng.standard_normal(n)); f = np.fft.rfftfreq(n, 1 / SR); X[(f < 5200) | (f > 12000)] = 0; x = np.fft.irfft(X, n); return soft(x / np.abs(x).max() * np.exp(-34 * T(sec)[:n]), 0.006)
CH = [(44, [60, 63, 67, 70]), (41, [56, 60, 63, 67]), (49, [56, 60, 65, 63]), (51, [58, 60, 63, 67]), (44, [60, 63, 67, 70]), (48, [58, 63, 67, 70]), (49, [56, 60, 65, 68]), (51, [58, 63, 65, 70])]   # A flat, F minor, D flat, E flat; A flat, C minor, D flat, E flat
MEL = [[(0, 75), (1, 79), (2, 82)], [(0, 80), (1.5, 79), (2, 75)], [(0, 77), (1, 80), (2, 84)], [(0, 82), (1.5, 79), (2, 75)], [(0, 75), (.5, 79), (1, 82), (2, 87)], [(0, 84), (1.5, 82), (2, 79)], [(0, 80), (1, 77), (2, 72)], [(0, 75), (1, 70), (2, 74 + 1)]]
for bar in range(BARS):
    root, ch = CH[bar]; b0 = bar * 3; full = bar >= 4
    put(pad(ch, 3), b0, 0.12); put(bass(root - 12 if root > 45 else root, 2.8), b0, 0.36); put(pulse(), b0, 0.55)
    if full: put(pulse(), b0 + 2, 0.24)
    for k, (b, m) in enumerate(MEL[bar]): put(glass(m), b0 + b, 0.27 if b == 0 else 0.22, (-0.3, 0.3, 0.05, -0.15)[k])
    for k, b in enumerate(np.arange(0, 3, 0.5)):           # the water under it: the chord, a note at a time
        put(glass(ch[(k * 3 + bar) % 4] + (0 if k % 2 else 12), 1.4), b0 + b, 0.07 if full else 0.05, 0.5 if k % 2 else -0.5)
    for b in (1, 2): put(hush(), b0 + b, 0.05 if full else 0.032, 0.2)
    for f, b, p in ((520, 1.75, -0.6), (700, 1.9, -0.4)) if bar % 2 else ((610, 2.6, 0.6),): put(bubble(f), b0 + b, 0.06, p)
d = out.copy()                                             # room: a few soft echoes, round the join as well
for k, (ms, g) in enumerate(((97, .20), (163, .16), (271, .12), (433, .08))): d += np.roll(out[:, ::-1] if k % 2 else out, round(SR * ms / 1000), axis=0) * g
out = d / np.abs(d).max() * 0.98; out = np.tanh(out * 1.1) / np.tanh(1.1) * 0.86
out = (out.mean(axis=1) * 32767 / max(1, np.abs(out.mean(axis=1)).max() / 0.86)).astype("<i2")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", "-", "-ar", "22050", "-c:a", "flac", "-compression_level", "12", str(OUT)], input=out.tobytes(), check=True)
print(OUT.name, N / SR, "s", OUT.stat().st_size, "bytes")
