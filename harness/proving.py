"""A person's passkey, shown once more, for a suite's step that goes through a door which asks for it.

Since Dec 24 (social/passkeys.py `proved`, the security pass's S1) four doors of the site ask that the browser
showed one of the signed-in person's own passkeys within five minutes: a passkey added, a passkey removed, the
account deleted, and an admin's sign-in link for somebody. A sign-in counts for its first five minutes. A page of
the site's does it by itself (passkey.js: the form says data-prove, and Chromium's virtual authenticator answers
as a phone's Face ID would). A step that posts such a form with a BARE CLIENT has no page to do it, and would be
refused whenever its person signed in more than five minutes before: green on a quick box and red on a slow one.
So it shows the passkey first, in the person's own page:

    import proving
    proving.prove(qua.pg, BASE)          # the person's own page: its browser holds their passkey
    c = qua.client()                     # ...whose cookie the client carries, so the note is its too
    c.post_form("/you/delete", {"confirm": "qua"})

The note is kept for the browser's session (the cookie's own id), which a client made from that browser's
cookies shares. prove() opens the person's Settings, where the two addresses ride (_passkey_words.html), and
answers "proved" or "proved already"; anything else it raises, with what the site said, so a step that could
not show its passkey stops there and not three lines on with a refusal that reads like the site's.
"""

PROVE = r"""async () => {
  const at = document.querySelector('[data-prove-options]'), meta = document.querySelector('meta[name="social-csrf"]');
  if (!at || !meta) return 'no way to show it on this page (' + location.pathname + ')';
  const buf = (s) => { s = String(s).replace(/-/g, '+').replace(/_/g, '/'); while (s.length % 4) s += '=';
    const bin = atob(s), out = new Uint8Array(bin.length); for (let i = 0; i < bin.length; i++) out[i] = bin.charCodeAt(i); return out.buffer; };
  const b64 = (b) => { const u = new Uint8Array(b); let s = ''; for (let i = 0; i < u.length; i++) s += String.fromCharCode(u[i]);
    return btoa(s).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, ''); };
  const post = async (url, body) => { const r = await fetch(url, { method: 'POST', credentials: 'same-origin',
    headers: { 'Content-Type': 'application/json', 'X-Social-CSRF': meta.getAttribute('content') }, body: JSON.stringify(body || {}) });
    let j = {}; try { j = await r.json(); } catch (e) {} j.status = r.status; return j; };
  const o = await post(at.getAttribute('data-prove-options'));
  if (o.proved) return 'proved already';
  if (!o.options) return 'refused: ' + o.status + ' ' + (o.error || '');
  const pk = Object.assign({}, o.options, { challenge: buf(o.options.challenge),
    allowCredentials: (o.options.allowCredentials || []).map(c => Object.assign({}, c, { id: buf(c.id) })) });
  let c;
  try { c = await navigator.credentials.get({ publicKey: pk }); } catch (e) { return 'no passkey answered: ' + e.name; }
  const r = c.response;
  const v = await post(at.getAttribute('data-prove-verify'), { credential: { id: c.id, rawId: b64(c.rawId), type: c.type,
    authenticatorAttachment: c.authenticatorAttachment || null, clientExtensionResults: {},
    response: { clientDataJSON: b64(r.clientDataJSON), authenticatorData: b64(r.authenticatorData), signature: b64(r.signature),
                userHandle: r.userHandle ? b64(r.userHandle) : null } } });
  return v.ok ? 'proved' : 'refused: ' + v.status + ' ' + (v.error || '');
}"""


def prove(pg, base, you="/you"):
    """Show `pg`'s person's passkey once more (pg: a page of their own browser, signed in). "proved" or
    "proved already"; raises AssertionError with what the site said otherwise."""
    pg.goto(base + you)
    pg.wait_for_selector("[data-prove-options]", state="attached", timeout=15000)
    said = pg.evaluate(PROVE)
    if said not in ("proved", "proved already"):
        raise AssertionError(f"the passkey could not be shown first: {said}")
    return said
