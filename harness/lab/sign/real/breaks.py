"""breaks.py A|B: each break in a copy of the tree, the part that should see it, and what went red."""
import os, re, subprocess, sys, time
W = sys.argv[1]; T = f"/tmp/claude-0/s/369627140072/scratchpad/brk{W}"; PY = "/tmp/skribl-venv/bin/python3"
O, C, I, F, WF, AP, FL, RL, SN, IL, HT = ("skribl/static/lib/ownink.js", "skribl/static/ownink.css", "skribl/static/lib/immersive.js", "skribl/static/lib/fullbar.js", "skribl/static/lib/watchfull.js", "skribl/static/app.js", "skribl/static/flip.js", "skribl/static/lib/replayline.js", "skribl/static/lib/signedname.js", "skribl/static/lib/inklift.js", "skribl/templates/skribl/skribl_flip.html")
B = [
 ("a color that can't be read is used as it is", O, "      if (reads(c, paper) >= READS) return c;\n", "      return c;\n", 1),
 ("a yellow is made mud", O, "LITTLE = 0.15;", "LITTLE = 0.6;", 1),
 ("no gap round a word", C, "  text-shadow: 4px 0px 0 var(--own-gap)", "  text-shadow: none; --no: 4px 0px 0 var(--own-gap)", 1),
 ("a gap round every word on a photo", O, "gap = t(0.5) >= (e.tagName === 'BUTTON' || e === line ? 3 : 4.5) && t(0.06) >= 3 ? 'transparent' : css(far);", "gap = css(far);", 1),
 ("the last resort isn't asked whether it reads", O, "h); if (reads(v, paper) >= READS) return v; }\n    return light", "h); return v; }\n    return light", 1),
 ("the ink has nothing to spare", O, "READS = 4.8, LITTLE", "READS = 4.5, LITTLE", 8),
 ("the line opens in one hop", O, "        if (still.matches) { S0.opened = S0.want; S0.v = 0; }", "        if (1) { S0.opened = S0.want; S0.v = 0; }", 2),
 ("the line never opens", O, "S0.held = true; S0.want = 1; wrap", "S0.held = true; wrap", 2),
 ("what is to come is laid straight down", O, "        const t = ahead ? gp : g;\n", "        const t = g, was1 = g.stroke; if (ahead) { g.globalAlpha = PALE; setTimeout(() => {}, 0); } else g.globalAlpha = 1;\n", 2),
 ("nothing steps aside", O, "S0.want = 1; wrap.classList.add('own-drag'); kick(); }", "S0.want = 1; kick(); }", 2),
 ("a finger across the drawing is still the old line's", O, "h.start = mine.start; h.seek = mine.seek; h.end = mine.end;", "", 2),
 ("no dot for a new color", O, "if (open > 0.5 && strip && strip.moments)", "if (0)", 2),
 ("no break for a sitting", O, "const cuts = ((S.o.sittings && S.o.sittings()) || []).map((v) => v * LW)", "const cuts = []", 2),
 ("a slow frame is caught up with", O, "Math.min(34, now - last)", "Math.min(400, now - last)", 2),
 ("the movement is worked out at the touch", O, "      if (lay || idle || !on || !S || !LW) return;\n", "      return;\n", 2),
 ("the line under the clock: no room over the finger", RL, "LIFT = 56", "LIFT = 20", 2),
 ("Play presses nothing", O, "go.addEventListener('click', () => { if (old.play) old.play.click(); kick(); });", "", 3),
 ("Loop's dot is not drawn", C, ":is(.own-loop, .own-picks button, .own-more button)[aria-pressed=\"true\"]::after", ":is(.own-picks button, .own-more button)[aria-pressed=\"true\"]::after", 3),
 ("Restart does nothing", O, "      if (old.again) old.again.click();\n", "      if (old.again) ;\n", 3),
 ("sound does nothing", O, "sound.addEventListener('click', () => { if (old.mute) old.mute.click(); });", "", 3),
 ("a song's two choices are not there", O, "      theirs(open);\n", "", 3),
 ("a speed is not picked", O, "b.dataset.r + '\"]').click();\n", "b.dataset.r + '\"]');\n", 3),
 ("Escape is left to the screen", O, "if (e.key === 'Escape' && !picks.hidden)", "if (0)", 3),
 ("left, its own line stays the quiet one's", O, "        unwear();\n        const mine", "        const mine", 7),
 ("the focus is not taken", O, "    if (had) { try { go.focus", "    if (0) { try { go.focus", 3),
 ("left alone, the marks can be pressed", C, ".chrome-asleep .own-foot *, .own-way .own-foot * { pointer-events: none !important; }", "", 8),
 ("a Flip has Fit", O, ".filter((b) => !b.hidden), rates", ".filter(() => 1), rates", 5),
 ("something runs along a Flip going round", O, "const round = () => !!pages() && playing() && !S0.held;", "const round = () => false;", 5),
 ("the Gallery's band doesn't say its pages", F, "return pl && pl.parts && pl.parts().pages;", "return null;", 5),
 ("the files are in the first open", "skribl/templates/skribl/_skribl_inline_player.html", "<script src=\"{{ skribl_asset('lib/immersive.js') }}\"", "<script src=\"{{ skribl_asset('lib/ownink.js') }}\" defer></script><script src=\"{{ skribl_asset('lib/immersive.js') }}\"", 6),
 ("a link's page doesn't wear it", AP, "      if (_own) _own[on ? 'start' : 'stop']();\n", "", 7),
 ("a link's page doesn't give the focus back", AP, "      if (had) pFull.focus({ preventScroll: true });\n", "", 7),
 ("the Pad and Flip don't wear it", WF, "      if (own) { was = null; own[on ? 'start' : 'stop'](); }\n", "", 7),
 ("Flip's line is nobody's", FL, "flipProgress._skScrub = {", "flipProgress._skNone = {", 7),
 ("Flip has no lib/replayline.js to wear it with", HT, "data-ink=\"{{ skribl_asset('lib/replayline.js') }} ", "data-ink=\"", 7),
 ("Draw back is left where its host wrote it", C, "calc(16px + env(safe-area-inset-bottom, 0px)) auto !important; z-index: 4;", "calc(16px + env(safe-area-inset-bottom, 0px)) auto; z-index: 4;", 1),
 ("the name stands on the old line", SN, "'.own-track,.player-progress:not([hidden])'", "'.player-progress:not([hidden])'", 8),
 ("nothing makes room for the words", O, "      if (going !== wrap.classList.contains('own-way')) wrap.classList.toggle('own-way', going);\n", "", 8),
 ("everything makes room for a stir", IL, "      stage.className = 'skribl-lift';\n", "      stage.className = 'skribl-lift is-way';\n", 8),
 ("the drawing alone is read, and not the sky", O, "    function shot() {\n", "    function shot() {\n      if (o.canvas && o.canvas()) { const g0 = ground(wrap); return { base: g0, w: 1, h: 1, k: 1e-6, top: 0, left: 0, d: new Uint8ClampedArray([...g0, 255]) }; }\n", 8),
 ("its files are not asked for ahead", I, "  if (doc.readyState === 'complete') early(); else global.addEventListener('load', early);\n", "", 6),
 ("the Pad brings them under the hand", I, "NAMED.ink && !global.SkriblWatchFull && ", "NAMED.ink && ", 6),
 ("a drawing playing in the Pad brings nothing", WF, " else if (o.playing()) global.SkriblImmersive.warm();", "", 6),
 ("Escape is heard by the foot alone", O, "    global.addEventListener('keydown', esc, true);\n", "    foot.addEventListener('keydown', esc);\n", 3),
 ("a Flip's page is a clock under a finger", O, "shape: null, tip: pageAt,", "shape: null,", 7),
 ("the words give way once and no more", O, "const LESS = ['short', 'shorter', 'shortest'];", "const LESS = ['short'];", 3),
 ("...beside the time as it is, and not at its widest", O, "      at.textContent = pageAt(1) || clockAt(1);\n", "", 3),
]
mine = [x for i, x in enumerate(B) if i % 2 == (W == "B")]
only = sys.argv[2:] and [int(v) for v in sys.argv[2].split(",")]
if only: mine = [B[i] for i in only]
for what, f, a, b, part in mine:
    p = f"{T}/{f}"; was = open(p).read()
    if was.count(a) != 1: print(f"?? {was.count(a)} of it: {what}", flush=True); continue
    open(p, "w").write(was.replace(a, b)); t = time.time()
    try:
        r = subprocess.run([PY, "harness/verify_ownink.py"], cwd=T, env={**os.environ, "OWNINK_ONLY": str(part)}, capture_output=True, text=True, timeout=170); out = r.stdout + r.stderr; code = r.returncode
    except subprocess.TimeoutExpired as e: out, code = (e.stdout or b"").decode() if isinstance(e.stdout, bytes) else (e.stdout or ""), "timeout"
    finally: open(p, "w").write(was)
    red = [re.sub(r"\s+—.*", "", x).strip()[7:150] for x in out.splitlines() if "[FAIL]" in x]; err = [x[:140] for x in out.splitlines() if re.search(r"Error:|Timeout", x)][:1]
    print(f"{'RED  ' if red or code not in (0,) else 'GREEN'} {B.index((what, f, a, b, part)):2} p{part} {what}  <- {red[:3] or err}  ({time.time() - t:.0f}s)", flush=True)
print("done", flush=True)
