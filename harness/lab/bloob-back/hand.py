"""The two breaks that would take all the memory, asked without a browser, under a cap: which of the four records, and what became of it."""
import re, sys, time, resource
src = open('/home/user/skribl-live-demo/skribl/bloobink.py').read()
for old, new in ([("        if len(out) + n >= most:\n            return None\n", "")] if sys.argv[1] == 'line' else [("                if due > most:\n                    return out, h * 2\n", "")] if sys.argv[1] == 'row' else []):
    assert src.count(old) == 1
    src = src.replace(old, new)
src = re.sub(r"^from \.(bloobs|describing|pictures) import .*$", "", src, flags=re.M).replace("from .validation import COORD_LIMIT, MAX_BRUSH, MAX_TOTAL_POINTS, _payload_ground", "COORD_LIMIT, MAX_BRUSH, MAX_TOTAL_POINTS = 1e7, 200, 200_000")
ink = {}
exec(compile(src, 'ink', 'exec'), ink)
def by_hand(letter, put, cap=300, lines=1):
    return {"page": [816, 612], "cap": cap, "pace": 1, "pens": [["#1f1b2e", 4, 0]], "letters": [letter], "lines": [{"at": [0, 1], "x": 0, "y": 400, "put": [0, 0, 0] * put}] * lines}
ways = {"a long letter, many times": by_hand([[0] + [0, 0, 0, 100] + [900, 900, 5, 0, -900, -900, 5, 0] * 2000], 5000), "one line a million long": by_hand([[0, 0, 0, 0, 100] + [10 ** 8, 0, 5, 0, -10 ** 8, 0, 5, 0] * 500], 1, cap=10),
        "a letter of two hundred lines, many times": by_hand([[0, 0, 0, 0, 100]] * 200, 5000, lines=26), "a pen held still": by_hand([[0] + [0, 0, 1, 0] * 9999] * 10, 1)}
for name, way in ways.items():
    t = time.perf_counter()
    try:
        n = sum(len(p) for _, p in ink["_lay"](way)[0])
    except MemoryError:
        n = "no memory left"
    print(f"  {name}: {n}, {time.perf_counter() - t:.2f} s, {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024} MB", flush=True)
