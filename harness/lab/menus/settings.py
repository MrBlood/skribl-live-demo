import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent))
from freeze import *
now, new = Site("http://localhost:5002"), Site("http://localhost:5003")
PLACES = ["notifications", "watching", "posts", "people", "passkeys", "signed-in"]
KINDS = {"replies": "on", "mentions": "on", "likes": "off", "follows": "off", "reposts": "off", "letters": "on", "badge": "on"}
def nudged(p):
    """Notifications as they are on a phone that said yes to them: its switches."""
    f = p.select_one("[data-push-panel]")
    if not f: return
    del f["hidden"]; f["class"] = f.get("class", []) + ["is-open", "is-still", "is-now"]
    for w in f.select("[data-push-when]"):
        if w["data-push-when"] == "on": w.attrs.pop("hidden", None)
        else: w["hidden"] = ""
    for k in f.select("[data-push-kind]"):
        for b in k.select("[data-choice]"): b["aria-pressed"] = "true" if b["data-choice"] == KINDS[k["data-push-kind"]] else "false"
    del f["data-push-panel"]
GO = {"/you": "set-a.html", **{"/you/" + k: f"set-a-{k}.html" for k in PLACES}}
now.page("set-now", "/you", edit=nudged, scripts=["pills.js"])
new.page("set-a", "/you", go=GO, edit=nudged, scripts=["pills.js"])
for k in PLACES: new.page("set-a-" + k, "/you/" + k, go=GO, edit=nudged, scripts=["pills.js"])
new.page("set-b", "/you?way=b", edit=nudged, scripts=["pills.js"])
