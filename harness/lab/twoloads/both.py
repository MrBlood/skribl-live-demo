"""The page the owner pressed and the real Pad (and Flip), each opened as it is: what each hands its own mist, and the two mists drawn from just that, dot by dot."""
import http.server, json, os, socketserver, sys, threading, functools
S = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'; TREE = os.path.abspath(sys.argv[1])      # (harness/lab here; the tree to read, with its suites)
os.chdir(TREE); sys.path[:0] = [TREE + '/harness', TREE + '/harness/tools']
src = open('harness/verify_start.py').read(); i = src.index("    @R.part(1)\n"); g = {'__file__': os.path.abspath('harness/verify_start.py'), '__name__': '__main__'}
H = functools.partial(http.server.SimpleHTTPRequestHandler, directory=S + 'start/page'); H.log_message = lambda *a: None
srv = socketserver.TCPServer(('127.0.0.1', 0), H); PORT = srv.server_address[1]; threading.Thread(target=srv.serve_forever, daemon=True).start()
body = src[:i] + '''
    PAGE = "http://127.0.0.1:%d/index.html"
    TELL = """;(() => { window.GOT = []; const say = (c, s, ink, o, r) => { GOT.push({ s, ink, pen: o.pen, wide: o.wide, box: o.box, long: r.long, D: c.width / o.box[0], at: performance.now() }); return r; };
      if (window.SkriblInkMist) { const f = SkriblInkMist.of; SkriblInkMist.of = (c, s, o) => say(c, s, o.ink, o, f(c, s, o)); } else { const f = vapour; vapour = function (c, s, kind, ink, o) { return say(c, s, ink, o, f(c, s, kind, ink, o)); }; } })();"""
    MIST, VAP = open("skribl/static/lib/inkmist.js").read(), open("%sstart/page/vapour.js").read()
    def args(kind, th):
        c = None
        if kind == "page":
            c = b.new_context(**PHONE, color_scheme=th); p = c.new_page(); p.route("**/vapour.js*", lambda r: r.fulfill(body=VAP + TELL, content_type="text/javascript")); p.goto(PAGE); s = None
        else:
            s = See(b, juno, before=lambda s: s.ctx.add_init_script(MET), **PHONE, color_scheme=th); p = s.pg; p.route("**/inkmist.js*", lambda r: r.fulfill(body=MIST + TELL, content_type="text/javascript")); p.goto(BASE + kind)
        for _ in range(120):
            if p.evaluate("() => !!window.GOT && GOT.length > 0"):
                break
            p.wait_for_timeout(100)
        r = p.evaluate("() => window.GOT && GOT[GOT.length - 1] || null"); (c or s).close(); return r
    out = {}
    pg = b.new_page(); pg.set_content("<body></body>"); pg.add_script_tag(content=open("%sstart/page/vapour.js").read()); pg.add_script_tag(content=open("skribl/static/lib/inkmist.js").read())
    for th in ("light", "dark"):
        A, B = args("page", th), args("/skribl-pad", th)
        for w, x in (("page", A), ("the Pad", B)):
            print(th, w, x and json.dumps({k: x[k] for k in ("ink", "pen", "wide", "long", "D")}), x and len(x["s"]), x and sum(map(len, x["s"])))
        if A and B:
            print(th, "dots painted, dots that differ, by how much at most (of 255):", json.dumps(pg.evaluate("""([A, B]) => { const near = (S) => { const x = Math.min(...S.flat().map((p) => p[0])), y = Math.min(...S.flat().map((p) => p[1])); return S.map((s) => s.map((p) => [p[0] - x + 40, p[1] - y + 80])); }, box = [260, 150], D = 3;
              const mk = () => { const c = document.createElement('canvas'); c.width = box[0] * D; c.height = box[1] * D; return c; }, P = mk(), Q = mk();
              const a = vapour(P, near(A.s), 'mist', A.ink, { wide: A.wide, box, pen: A.pen, ground: [0, 0, 0] }), z = SkriblInkMist.of(Q, near(B.s), { wide: B.wide, box, ink: B.ink, pen: B.pen }), out = {};
              [0, 200, 400, 600, 800, 1000, 1200, 1500, 1800].forEach((t) => { a.at(t); z.at(t); const p = P.getContext('2d').getImageData(0, 0, P.width, P.height).data, q = Q.getContext('2d').getImageData(0, 0, Q.width, Q.height).data; let n = 0, m = 0, on = 0;
                for (let i = 0; i < p.length; i += 4) { if (p[i + 3] || q[i + 3]) on++; let e = Math.abs(p[i + 3] - q[i + 3]); for (let c = 0; c < 3; c++) e = Math.max(e, Math.abs(p[i + c] * p[i + 3] - q[i + c] * q[i + 3]) / 255); if (e > .5) n++; m = Math.max(m, e); } out[t] = [on, n, Math.round(m * 10) / 10]; }); return out; }""", [A, B])))
    os._exit(0)
''' % (PORT, S, S)
exec(compile("import os\n" + body, 'both', 'exec'), g)
