"""The ten, whole: ten.json {key: payload} in the order they are met, and who posted each."""
import base64, json
from ten import *      # noqa: F403
made = json.load(open("made.json")); photo = {"data": "data:image/jpeg;base64," + base64.b64encode(open("dusk.jpg", "rb").read()).decode(), "name": "dusk.jpg", "fit": "cover", "offset": {"x": .5, "y": .5}, "zoom": 1, "opacity": 1, "blur": 0}
I, cx, cy = "#1f1b2e", 265.5, 400      # the sun in its glasses
def lens(x, s): return [(x - 40, cy - 34), (x + 38, cy - 36), (x + 42, cy - 8), (x + 26, cy + 22), (x - 8, cy + 27), (x - 36, cy + 8), (x - 41, cy - 20), (x - 40, cy - 34)]
def fill(x): return [(x + (-1) ** m * (34 - abs(m - 5) * 1.5) + 0, cy - 30 + m * 4.6) for m in range(12)]
sun = [(lens(cx - 52, 1), I, 6.5, .85), (fill(cx - 52), I, 9, 2.0), (lens(cx + 52, 1), I, 6.5, .85), (fill(cx + 52), I, 9, 2.0), ([(cx - 12, cy - 26), (cx, cy - 32), (cx + 12, cy - 26)], I, 6, .9), ([(cx - 92, cy - 30), (cx - 112, cy - 42)], I, 6, 1.0), ([(cx + 92, cy - 30), (cx + 112, cy - 42)], I, 6, 1.0), ([(cx - 44, cy + 50), (cx - 20, cy + 72), (cx + 14, cy + 74), (cx + 44, cy + 46)], I, 7, .8), ([(cx - 52, cy + 46), (cx - 44, cy + 52)], I, 5, 1), ([(cx + 38, cy + 44), (cx + 52, cy + 40)], I, 5, 1)]
for a in range(9):
    t = -3.14 + a * 3.14 / 8; r0, r1 = 138, 166 + 9 * (a % 2); sun.append(([(cx + r0 * math.cos(t), cy + r0 * math.sin(t)), (cx + (r0 + r1) / 2 * math.cos(t + .03), cy + (r0 + r1) / 2 * math.sin(t + .03)), (cx + r1 * math.cos(t), cy + r1 * math.sin(t))], "#fff4da", 7, .9))
ten = {"curly": made["curly"], "cat": relay("cat", (40, 190, 491, 800)), "bounce": relay("flip-bounce", (36, 190, 495, 720), paper="#c9ecd9"), "skull": relay("skull", (34, 120, 497, 905), paper="#17131f", inks={"#1f1b2e": "#c9bcff"}), "flower": made["flower"],
       "sun": perform([(a, b, c, d * .5) for a, b, c, d in sun], "#1a1838", seed=41, gap=.9, photo=photo), "pears": made["pears"], "sea": made["sea"], "pug": relay("pug", (209, 20, 607, 591), size=(816, 612), paper="#cfe3ff")}
json.dump(ten, open("ten.json", "w")); print({k: [len(d["frames"]), max(p["t"] for p in d["frames"][0]["strokes"])] for k, d in ten.items()})
