import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent))
from freeze import *
art = (S / "mk/art.json").read_text(); (S / "mk/sheetup-1.js").write_text((S / "mk/sheetup.js").read_text().replace("__ART__", art))
COVER = ".mock-cover{position:fixed;inset:0;z-index:99999;background:#f7f5fa;transition:opacity .24s ease}:root[data-theme=dark] .mock-cover{background:#0f1218}.mock-cover.is-gone{opacity:0}"
for name, port in (("post-now", 5002), ("post-new", 5003)):
    s = Site(f"http://localhost:{port}"); s.page(name, "/skribl-pad", scripts=["sheetup-1.js"], extra=COVER)
