"""Every file a page of the Pad's asks for, asked for once, so that a server just started has read them through. argv: base"""
import re, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
B = sys.argv[1]; get = lambda u: urllib.request.urlopen(u if u.startswith("http") else B + u, timeout=120).read()  # noqa: E731
page = get("/skribl-pad").decode() + get("/flip").decode(); urls = sorted(set(re.findall(r'["\'](/static/[^"\'\\ ]+)', page)))
with ThreadPoolExecutor(4) as x: print(len(urls), "files", sum(len(b) for b in x.map(get, urls)) // 1024, "KB")
