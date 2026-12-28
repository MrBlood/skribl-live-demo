"""The page: one file, with the desk's css and js in it, and the pictures beside it."""
S = "/tmp/claude-0/s/154058375957/scratchpad/side/"
css, js = open(S + "desk.css").read(), open(S + "desk.js").read()
WAYS = [("d", "1. On the edge, in the pill’s paper", "They come out of the side of your window and never move, so your hand learns where they are. The cream card goes to whichever drawer’s open, the way it does for Pad and Bloob.", "This is the one I’d pick."),
        ("c", "2. On the edge, in the drawers’ lilac", "The same place, quieter. It’s the color the drawers are now.", ""),
        ("a", "3. Beside your drawing", "Closer to your pen on a big screen. They step aside with your drawing when a drawer opens.", ""),
        ("b", "4. On your drawing’s own edge", "Paper tabs, like the dividers in a sketchbook. The one you open is one piece with its drawer.", "")]
sections = "".join(f'''
<section><div class="t"><h2>{h}</h2><p>{p}{f' <b>{pick}</b>' if pick else ''}</p></div>
<div class="near"><div class="desk" data-way="{w}"></div></div><div class="far"><p class="small t">The whole screen</p><div class="whole"><div class="desk" data-way="{w}" data-mirror="1"></div></div></div></section>''' for w, h, p, pick in WAYS)
html = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Tabs down the side</title>
<meta name="claude:search" content="Four ways to put tabs at the side in a drawing app on a computer, to open its Pen, Text, Photo and Music drawers in one press. Each is a working mock over the real screens, in light and dark, for a sketch pad and a flipbook editor.">
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
:root{{color-scheme:light;--bg:#f7f5fa;--ink:#14171d;--soft:#4b5563;--line:#dcd4f3;--card:#fff;--lilac:#e2d9ff;--deep:#6d4cf0}}
@media(prefers-color-scheme:dark){{:root:not([data-theme=light]){{color-scheme:dark;--bg:#0f1218;--ink:#eef1f6;--soft:#b7bfcc;--line:#3a3460;--card:#1a1730;--lilac:#3d3179;--deep:#c1b2ff}}}}
:root[data-theme=dark]{{color-scheme:dark;--bg:#0f1218;--ink:#eef1f6;--soft:#b7bfcc;--line:#3a3460;--card:#1a1730;--lilac:#3d3179;--deep:#c1b2ff}}
*{{box-sizing:border-box;min-width:0}}
body{{margin:0;background:var(--bg);color:var(--ink);font:17px/1.45 system-ui,-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;overflow-x:clip}}
main{{max-width:1180px;margin:0 auto;padding:0 0 64px}}
.t{{padding-left:16px;padding-right:16px}}
h1{{font-size:clamp(32px,8vw,46px);line-height:1.05;letter-spacing:-.02em;margin:0;padding-top:20px;font-weight:800;text-wrap:balance}}
h2{{font-size:24px;line-height:1.15;letter-spacing:-.012em;margin:0;padding:40px 0 4px;font-weight:760}}
p{{margin:0;padding:8px 0 0;text-wrap:pretty;max-width:66ch}}.t>p{{max-width:66ch}}.lead{{font-size:19px;line-height:1.4}}.small{{font-size:15px;color:var(--soft)}}
.pick{{position:sticky;top:0;z-index:20;background:var(--bg);padding:10px 0;margin-top:8px}}
.pick>div{{display:grid;grid-template-columns:1fr 1fr;gap:8px;max-width:472px;padding:0 16px}}
.seg{{display:flex;background:var(--card);border-radius:23px;box-shadow:inset 0 0 0 1px var(--line);padding:3px}}
.seg button{{all:unset;box-sizing:border-box;cursor:pointer;flex:1;min-height:40px;border-radius:20px;font-weight:650;font-size:15px;line-height:40px;text-align:center;color:var(--soft);-webkit-tap-highlight-color:transparent}}
.seg button[aria-pressed=true]{{background:var(--lilac);color:var(--ink)}}
.seg button:focus-visible{{outline:3px solid var(--deep);outline-offset:2px}}
.near,.whole{{position:relative;overflow:hidden;overflow:clip;margin-top:14px}}
.near .desk,.whole .desk{{position:absolute;left:0;top:0}}
.whole{{margin:8px 16px 0;border-radius:8px}}
@media(min-width:760px){{.far{{display:none}}.near{{margin-left:16px;margin-right:16px;border-radius:14px;box-shadow:0 0 0 1px var(--line)}}}}
ul{{margin:0;padding:8px 0 0 20px;max-width:64ch}}li{{padding:5px 0}}
{css}
</style>
</head>
<body>
<main>
<div class="t"><h1>Tabs down the side</h1><p class="lead">Your idea, on the real Pad and Flip. Press a tab and its drawer opens. Press it again, or your drawing, and it goes.</p><p class="small">For a computer. Nothing’s built yet.</p></div>
<div class="pick"><div><div class="seg" id="ed" role="group" aria-label="Which editor"><button type="button" data-v="pad">Pad</button><button type="button" data-v="flip">Flip</button></div><div class="seg" id="th" role="group" aria-label="Light or dark"><button type="button" data-v="light">Light</button><button type="button" data-v="dark">Dark</button></div></div></div>
{sections}
<section class="t"><h2>What’s in them</h2><p>Pen, Text, Photo and Music: the four drawers there are on a computer. On your words they’d be Style, Size and Ink.</p><p>Text hides behind Shape today, two presses in the Pad and three in Flip. Here it’s one.</p>
<h2>What it would change</h2><ul><li>The photo-and-music button leaves the row under your drawing, on a computer only. It’d be there twice. (It’s gone in these pictures.)</li><li>Pen, Eraser and Shape stay in that row. They’re what’s in your hand; the tabs are what’s in the drawers.</li><li>The › on a drawer goes. Its tab does that.</li><li>In a small window, with no room beside your drawing, it all stays as it is now.</li></ul></section>
</main>
<script>
{js}
</script>
<script>
{{ const $ = (q) => document.querySelector(q), S = {{ ed: 'pad', th: matchMedia('(prefers-color-scheme: dark)').matches && document.documentElement.dataset.theme !== 'light' || document.documentElement.dataset.theme === 'dark' ? 'dark' : 'light' }};
  const all = [...document.querySelectorAll('.desk')].map((el) => ({{ el, way: el.dataset.way, mirror: !!el.dataset.mirror, on: null }}));
  function show() {{
    for (const k of ['ed', 'th']) document.querySelectorAll(`#${{k}} button`).forEach((e) => e.setAttribute('aria-pressed', String(e.dataset.v === S[k])));
    for (const d of all) d.api = Desk(d.el, {{ way: d.way, ed: S.ed, th: S.th, open: d.on, said: (on) => {{ d.on = on; if (d.mirror) return; const m = all.find((x) => x.mirror && x.way === d.way); if (m && m.api && m.api.on() !== on) m.api.open(on || m.api.on()); }} }});
    for (const d of all) if (d.mirror) {{ d.el.inert = true; d.el.setAttribute('aria-hidden', 'true'); }}
  }}
  for (const k of ['ed', 'th']) $('#' + k).onclick = (e) => {{ const t = e.target.closest('button'); if (t) {{ S[k] = t.dataset.v; show(); }} }};
  // On a phone, up close: the corner where the tabs are. On a computer, the whole screen.
  function fit() {{
    const w = innerWidth, near = w < 760, k = near ? w / 560 : Math.min(1, ($('main').clientWidth - 32) / 1440);
    document.querySelectorAll('.near').forEach((n) => {{ n.style.height = (near ? 440 : 789) * k + 'px'; n.firstElementChild.style.transform = `scale(${{k}}) translateX(${{near ? -880 : 0}}px)`; n.firstElementChild.classList.toggle('close', near); }});
    const v = (w - 32) / 1440; document.querySelectorAll('.whole').forEach((n) => {{ n.style.height = 789 * v + 'px'; n.firstElementChild.style.transform = `scale(${{v}})`; }});
  }}
  show(); fit(); addEventListener('resize', fit); }}
</script>
</body>
</html>
'''
open(S + "index.html", "w").write(html); print(len(html))
