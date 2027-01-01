# Make as it is today (two doors), on a second server over the same practice site with the door shut; and the page's pictures made small
import json, os, subprocess, sys, time, urllib.request
S = "/tmp/claude-0/s/423820022039/scratchpad"; sys.path.insert(0, S)
env = dict(os.environ, **json.load(open(S + "/site/site.json"))["env"], SKRIBL_SOCIAL_BLOOB_DOOR="0")
srv = subprocess.Popen([sys.executable, "-m", "flask", "--app", "app", "run", "--port", "5003", "--no-reload"], cwd="/home/user/skribl-live-demo", env=env, stdout=open(S + "/logs/now-server.log", "w"), stderr=subprocess.STDOUT)
try:
    for _ in range(60):
        try: urllib.request.urlopen("http://localhost:5003/healthz", timeout=2); break
        except Exception: time.sleep(.5)
    from playwright.sync_api import sync_playwright
    for where in ("phone", "desk"):
        for th in ("light", "dark"):
            sys.argv = ["door.py", th, where]; sys.modules.pop("door", None); import door; door.B = "http://localhost:5003"
            with sync_playwright() as p:
                b = p.chromium.launch(); pg, errs = door.page(b); door.make(pg)
                if where == "phone": door.ownphone.home_bar(pg)
                pg.screenshot(path=f"{S}/sizes/now-{where}-{th}.png"); print(where, th, pg.evaluate("() => document.querySelectorAll('.cmp-doors .make-door').length"), errs[:2], flush=True); b.close()
finally:
    srv.terminate()
