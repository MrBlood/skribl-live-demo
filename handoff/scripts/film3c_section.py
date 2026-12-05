    # HOW IT WAS RUN (the handoff kit; never committed to main): this section, as it stands, was pasted into a
    # temporary copy of harness/verify_socialposts.py on 3c's tree, just before the line
    #     if part(8, "no page errors, no console errors, no CSP violations"):
    # and run against a server on that tree with SOCIALPOSTS_PART=film (so no other part runs). It wrote the
    # clips 1-card, 2-draws and 3-dark into OUT; handoff/films/3c-card-opens.mp4 is them joined. Papers are
    # JPEG, as the editors post them: the server never serves WebP, and the first film's WebP paper vanished.

    # ---- FILM 3c (a temporary copy of the suite's fixture; never committed) ---------------------------------------
    import io as _io
    import subprocess as _sp
    from PIL import Image as _Im
    OUT = Path("/tmp/claude-0/-home-user-skribl-live-demo/c1afefe2-10b5-5595-8881-8ebcee7fd604/scratchpad/wrap/film3c2")
    OUT.mkdir(parents=True, exist_ok=True)
    PAPERS = ROOT / "skribl" / "static" / "papers"
    DEMOS = ROOT / "skribl" / "static" / "help" / "demos"

    def paper_url(name):
        buf = _io.BytesIO()
        _Im.open(PAPERS / f"{name}.webp").convert("RGB").save(buf, "JPEG", quality=90)
        return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()

    def card_url(name, w=816, h=612):
        x, y, dw, dh = plate_of(w, h)
        im = _Im.new("RGB", (1200, 630), (246, 243, 255))
        im.paste(_Im.open(PAPERS / f"{name}.webp").convert("RGB").resize((dw, dh), _Im.LANCZOS), (x, y))
        buf = _io.BytesIO()
        im.save(buf, "PNG")
        return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()

    wren = someone(b, "wren", "Wren Apper")
    cw = wren.client()
    cw.get("/social/")

    def drawn_card(demo):
        """The demo as the player paints it at its end (SkriblInline.engine, the calls lib/paperdraws.js makes), in
        a share card's plate: a plain post's picture, as the editors make one."""
        body = json.loads((DEMOS / f"{demo}.json").read_text())
        ctx, pg = browser_as(b, wren, scheme="light", scale=1)
        pg.goto(BASE + "/social/")
        pg.wait_for_function("() => !!(window.SkriblInline && SkriblInline.engine)", timeout=20000)
        url = pg.evaluate("""(d) => { const f = d.frames[0], cs = d.canvasSize, k = 2,
            W = Math.round(cs.cssWidth * k), H = Math.round(cs.cssHeight * k),
            cv = document.createElement('canvas'), ink = document.createElement('canvas');
          cv.width = ink.width = W; cv.height = ink.height = H;
          const g = cv.getContext('2d');
          g.fillStyle = (f.background && f.background.color) || '#ffffff'; g.fillRect(0, 0, W, H);
          const x = ink.getContext('2d'), E = SkriblInline.engine, tl = E.timeline(f.strokes, d.pauseMode);
          x.setTransform(k, 0, 0, k, 0, 0);
          const c = E.comp(x, ink, tl, k); E.replay(x, tl, 0, Infinity, c); if (c) { c.finish(); c.present(); }
          g.drawImage(ink, 0, 0); return cv.toDataURL('image/png'); }""", body)
        close_ctx(ctx, pg)
        x, y, dw, dh = plate_of(816, 612)
        im = _Im.new("RGB", (1200, 630), (246, 243, 255))
        art = _Im.open(_io.BytesIO(base64.b64decode(url.split(",", 1)[1]))).convert("RGB")
        art.save(OUT / f"{demo}-drawn.png")
        im.paste(art.resize((dw, dh), _Im.LANCZOS), (x, y))
        buf = _io.BytesIO()
        im.save(buf, "PNG")
        return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()

    def post(words, demo, paper=None, name=None, thumb=None):
        body = json.loads((DEMOS / f"{demo}.json").read_text())
        if paper:
            body["wrap"] = {"paper": paper}
            body["wrapPaper"] = paper_url(name)
            body["thumbnail"] = card_url(name)
        elif thumb:
            body["thumbnail"] = thumb
        st, j = cw.post_json("/social/posts", {"words": words, "payload": body})
        print("posted", words, st, str(j)[:120], flush=True)
        return j.get("post") if st == 200 and isinstance(j, dict) else None

    # Oldest first: the paper that draws itself waits lowest, below the fold.
    draws = post("Stars for you. Watch them come.", "pen", {"see": 0, "off": "lift", "ready": "stars", "before": "draws"}, "stars")
    plain = post("Mirror, mirror", "mirror", thumb=drawn_card("mirror"))
    still = post("A cat, wrapped for you", "cat", {"see": 0, "off": "lift", "ready": "blooby"}, "blooby")
    ON = "document.querySelector('[data-post=\"' + id + '\"] [data-skribl-inline]')"
    TAPMARK = """([x, y]) => { const d = document.createElement('div');
      d.style.cssText = 'position:fixed;left:' + (x - 22) + 'px;top:' + (y - 22) + 'px;width:44px;height:44px;border-radius:50%;background:rgba(31,27,46,.28);box-shadow:0 0 0 2px rgba(255,255,255,.9);z-index:2147483647;pointer-events:none;transition:opacity .5s .15s,transform .5s .15s';
      document.body.appendChild(d); requestAnimationFrame(() => requestAnimationFrame(() => { d.style.opacity = '0'; d.style.transform = 'scale(1.4)'; }));
      setTimeout(() => d.remove(), 900); }"""

    def tap_card(pg, pid):
        xy = pg.evaluate("(id) => { const r = ON.getBoundingClientRect(); return [r.left + r.width * 0.6, r.top + r.height * 0.45]; }"
                         .replace("ON", ON), pid)
        pg.evaluate(TAPMARK, xy)
        pg.wait_for_timeout(120)
        pg.touchscreen.tap(*xy)

    def film(name, scheme, act):
        d = OUT / name
        d.mkdir(exist_ok=True)
        for f in d.glob("f_*.jpg"):
            f.unlink()
        ctx, pg = browser_as(b, wren, scheme=scheme, scale=2)
        pg.goto(BASE + "/social/")
        pg.wait_for_function("(id) => { const a = ON; return !!(a && a.querySelector('.wrap-paper')); }".replace("ON", ON),
                             arg=still, timeout=20000)
        pg.evaluate("() => window.scrollTo(0, 0)")
        pg.wait_for_timeout(1200)
        cdp = ctx.new_cdp_session(pg)
        frames = []

        def on_frame(ev):
            frames.append((ev["metadata"]["timestamp"], ev["data"]))
            try:
                cdp.send("Page.screencastFrameAck", {"sessionId": ev["sessionId"]})
            except Exception:
                pass
        cdp.on("Page.screencastFrame", on_frame)
        cdp.send("Page.startScreencast", {"format": "jpeg", "quality": 92, "maxWidth": 804, "maxHeight": 1748, "everyNthFrame": 1})
        act(pg)
        cdp.send("Page.stopScreencast")
        pg.wait_for_timeout(200)
        close_ctx(ctx, pg)
        lines = []
        for i, (ts, data) in enumerate(frames):
            (d / f"f_{i:04d}.jpg").write_bytes(base64.b64decode(data))
        for i in range(len(frames)):
            dur = (frames[i + 1][0] - frames[i][0]) if i + 1 < len(frames) else 0.6
            lines.append(f"file 'f_{i:04d}.jpg'\nduration {max(0.001, dur):.4f}\n")
        lines.append(f"file 'f_{len(frames) - 1:04d}.jpg'\n")
        (d / "frames.txt").write_text("".join(lines))
        _sp.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(d / "frames.txt"),
                 "-vf", "scale=804:-2,fps=30", "-pix_fmt", "yuv420p", "-c:v", "libx264", "-crf", "20", str(OUT / f"{name}.mp4")],
                check=True)
        print(name, len(frames), "frames over", round(frames[-1][0] - frames[0][0], 2), "s", flush=True)

    def act_still(pg):
        pg.wait_for_timeout(2000)
        tap_card(pg, still)
        pg.wait_for_timeout(7000)

    def act_draws(pg):
        pg.wait_for_timeout(900)
        pg.evaluate("(id) => ON.scrollIntoView({ behavior: 'smooth', block: 'center' })".replace("ON", ON), draws)
        pg.wait_for_timeout(5600)
        tap_card(pg, draws)
        pg.wait_for_timeout(5200)

    def act_dark(pg):
        pg.wait_for_timeout(2200)
        tap_card(pg, still)
        pg.wait_for_timeout(4200)

    film("1-card", "light", act_still)
    film("2-draws", "light", act_draws)
    film("3-dark", "dark", act_dark)
    (OUT / "list.txt").write_text("".join(f"file '{OUT / n}.mp4'\n" for n in ("1-card", "2-draws", "3-dark")))
    _sp.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(OUT / "list.txt"),
             "-c", "copy", str(OUT / "card-opens.mp4")], check=True)
    print("ERRS", ERRS[:6], flush=True)
    b.close()
