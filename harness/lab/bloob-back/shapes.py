"""The shape a one-sided paper starts in, and how large, on main and without the tab, at 48 windows.  shapes.py pad|flip"""
import sys, json
from concurrent.futures import ThreadPoolExecutor
from playwright.sync_api import sync_playwright
MODE = sys.argv[1]; PATHS = {"pad": "/skribl-pad?compose=1", "flip": "/flip?compose=1"}
PHONES = [(w, h) for w, h in ((320, 568), (344, 882), (360, 640), (360, 740), (375, 667), (375, 812), (390, 664), (390, 844), (393, 852), (402, 724), (402, 812), (402, 874), (412, 915), (414, 736), (430, 850), (430, 932), (440, 874), (440, 956), (568, 320), (667, 375), (812, 375), (844, 390), (932, 430))]
TABLETS = [(744, 1133), (768, 1024), (810, 1080), (820, 1180), (834, 1194), (1024, 1366), (1133, 744), (1024, 768), (1180, 820), (1366, 1024)]
DESKS = [(900, 520), (1024, 600), (1280, 720), (1280, 800), (1366, 768), (1440, 789), (1440, 900), (1504, 744), (1536, 864), (1600, 900), (1680, 1050), (1920, 940), (1920, 1080), (2560, 1300), (700, 900)]
ASK = """() => { const c = document.querySelector('#canvas, #pad'), f = document.querySelector('.canvas-wrap, .flip-wrap').getBoundingClientRect(); return [Math.round(f.width), Math.round(f.height), +(f.width / f.height).toFixed(2), +f.top.toFixed(1), +(innerHeight - f.bottom).toFixed(1)]; }"""
out = {}
with sync_playwright() as p:
    b = p.chromium.launch()
    for kind, sizes, kw in (("phone", PHONES, dict(is_mobile=True, has_touch=True)), ("tablet", TABLETS, dict(is_mobile=True, has_touch=True)), ("desk", DESKS, {})):
        for w, h in sizes:
            got = []
            for port in (5004, 5006):
                c = b.new_context(viewport={"width": w, "height": h}, service_workers="block", **kw); g = c.new_page(); g.goto(f"http://localhost:{port}" + PATHS[MODE]); g.wait_for_function("() => window.__skriblBoot && (window.__skriblBoot.pad || window.__skriblBoot.flip)"); g.wait_for_timeout(120); got.append(g.evaluate(ASK)); c.close()
            out[f"{kind} {w}x{h}"] = got
    b.close()
bad = {k: v for k, v in out.items() if abs(v[0][2] - v[1][2]) > .02 or v[1][0] < v[0][0] - 1}
grew = sum(v[1][0] > v[0][0] for v in out.values())
print(MODE, len(out), "windows; another shape or smaller:", bad or "none", "; larger at", grew, "; the owner's phone", out.get("phone 402x812"), "; a desk", out.get("desk 1440x900"))
