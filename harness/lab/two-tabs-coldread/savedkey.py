"""Somebody with no account saved their drawing's link and its delete key; later they changed it (its key still its key). On another device they use the link and the key they saved."""
from kit import *
from collections import Counter
c0 = app.test_client(); T = re.search(r"skribl_csrf=([^;]+)", " ".join(c0.get("/skribl-pad", base_url=BASE).headers.getlist("Set-Cookie"))).group(1)
def api(verb, sid, body): return c0.open(f"/api/skribls/{sid}", method=verb, json=body, headers={"X-Skribl-CSRF": T}, base_url=BASE, environ_base=addr())
said = Counter()
for _ in range(5):
    clear(); sid, key = loose(None); v1 = api("PUT", sid, {"payload": drawing(lines=CHANGED), "deleteToken": key}).get_json()["id"]
    r = api("DELETE", sid, {"deleteToken": key}); link = app.test_client().get(f"/s/{sid}", base_url=BASE, follow_redirects=True).status_code
    said[f"the link and key they saved: {r.status_code} {(r.get_json(silent=True) or {}).get('error', '')} | the drawing plays: {play(v1)}, the link they saved opens it: {link}"] += 1
tally("their own key", said); bye()
