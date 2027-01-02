"""ten.json and bloob.json -> page/ten.js: what the page needs of each and no more. Points are [x, y, width, ms] to a tenth."""
import json, base64
Q = "/tmp/claude-0/s/369627140072/scratchpad/q/"; A = json.load(open(Q + "ten.json")); B = json.load(open(Q + "bloob.json"))
NAMES = {"curly": "Curly", "cat": "Is that tuna?", "bounce": "Bounce", "skull": "Old Tom", "flower": "For Nana", "sun": "Too bright", "pears": "Two pears", "sea": "Out past the buoy", "pug": "Gus", "bloob": "The door"}
ORDER = ["curly", "cat", "bounce", "skull", "flower", "sun", "pears", "sea", "pug", "bloob"]
SONG = [57, 64, 69, 62, 69, 74, 55, 62, 71, 60, 67, 72, 57, 64, 72, 62, 69, 77, 55, 64, 71, 60, 64, 72]
def strokes(f, thin=1.1):
    out = []
    for p in f["strokes"]:
        if p.get("start") or not out: out.append({"c": p["color"], "p": []}); last = None
        q = out[-1]["p"]; v = [round(p["x"], 1), round(p["y"], 1), round(p["size"], 2), round(p["t"])]
        q += v
    return out
ten = []
for k in ORDER:
    d = B if k == "bloob" else A[k]; f0 = d["frames"][0]; bg = (d.get("background") or f0["background"])["color"]; one = {"key": k, "name": NAMES[k], "by": "Juno Park · @juno", "w": d["canvasSize"]["cssWidth"], "h": d["canvasSize"]["cssHeight"], "paper": bg}
    if k == "bounce": one.update(pages=[strokes(f) for f in d["frames"]], fps=d["fps"])
    else: one["strokes"] = strokes(f0)
    if k == "sun": one["photo"] = "data:image/jpeg;base64," + base64.b64encode(open(Q + "page/dusk.jpg", "rb").read()).decode()      # (inside the page: a picture that came as a file of its own can't be read where the page is framed)
    if k == "sea": one["song"] = SONG
    if k == "bloob": one["wrote"] = 1
    ten.append(one); print(k, len(json.dumps(one, separators=(",", ":"))) // 1000, "KB")
open(Q + "page/ten.js", "w").write("/* Ten posts: seven drawn by a hand's own rules or through the real Pad, a Flip, a Bloob the Pad wrote, and one on a photograph that is nobody's. */\nwindow.TEN = [\n" + ",\n".join(json.dumps(x, separators=(",", ":"), ensure_ascii=False) for x in ten) + "\n];\n")
