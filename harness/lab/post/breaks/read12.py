TS = "skribl/static/lib/twosides.js"; PC = "skribl/static/papertabs.css"; SC = "social/static/social.css"
B = [
 ("n-min", PC, "min-width: min(100%, var(--two-wide, 195px)); ", "", "2"),
 ("n-round", PC, "border-radius: min(var(--radius, 16px), var(--two-room, 99px)); }", "}", "2"),
 ("n-link", PC, "body.has-two .canvas-wrap:not(:fullscreen, .is-immersive-page) { border-radius: min(var(--r-frame, 14px), var(--two-room, 99px)); }\n", "", "2,12"),
 ("n-origin", PC, " transform-origin: 50% 100%;", "", "2"),
 ("n-toob", SC, "{ min-width: 0; margin-top: 26px;", "{ margin-top: 26px;", "2,9"),
 ("n-room", TS, "      el.style.setProperty('--two-room', Math.max(10, Math.floor(room)) + 'px');\n", "", "2"),
 ("n-floor", TS, "Math.max(10, Math.floor(room))", "Math.max(0, Math.floor(room))", "2"),
 ("n-wide", TS, "      el.style.setProperty('--two-wide', wide + 28 + 'px');\n", "", "2"),
 ("n-scale", TS, "      tabs.style.transform = room < 10 ? 'scale(' + Math.max(.6, (f.width - 20) / wide).toFixed(3) + ')' : '';\n", "", "2"),
 ("n-least", TS, "Math.max(.6, (f.width - 20) / wide)", "((f.width - 20) / wide)", "2"),
]
