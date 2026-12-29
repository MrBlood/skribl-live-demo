"""a film of evening on the practice Blooby, a frame at a time by the page's own clock: film.py <post> <out.mp4> [light|dark]"""
import json, sys, io, subprocess, os
sys.path[:0]=['/home/user/skribl-live-demo/harness/tools']; import ownphone, imageio_ffmpeg
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw
S='/tmp/claude-0/s/690668761740/scratchpad'; BASE='http://localhost:'+os.environ.get('FILM_PORT','5006'); P=json.load(open(S+'/art/posts.json')); key, out = sys.argv[1], sys.argv[2]; scheme = sys.argv[3] if len(sys.argv)>3 else 'light'
HOLD=open(S+'/look/eve.py').read().split('HOLD="""')[1].split('"""')[0].replace('t += 16;', 't += Math.min(16, left);')
FPS=30; n=0; W,H=804,1624
ff=subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-pix_fmt','yuv420p','-crf','17','-preset','slow','-movflags','+faststart',out],stdin=subprocess.PIPE)
def put(im, times=1):
    global n
    im=im.convert('RGB').resize((W,H)) if im.size!=(W,H) else im.convert('RGB')
    for _ in range(times): ff.stdin.write(im.tobytes()); n+=1
def dot(im, x, y, a):      # a finger, as it touches
    o=Image.new('RGBA',im.size,(0,0,0,0)); d=ImageDraw.Draw(o); r=26*2; d.ellipse([x*2-r,y*2-r,x*2+r,y*2+r],fill=(109,76,240,int(70*a)),outline=(109,76,240,int(190*a)),width=4); return Image.alpha_composite(im.convert('RGBA'),o)
with sync_playwright() as pw:
    b=pw.chromium.launch(); kw=dict(ownphone.SCREEN); kw['device_scale_factor']=2; c=b.new_context(color_scheme=scheme, **kw); ownphone.dress(c)
    c.add_init_script("try { localStorage.setItem('skribl.hello.v1','1'); localStorage.setItem('blooby.tvTip','1'); localStorage.setItem('blooby.nameTip','1'); } catch (e) {}"+HOLD)
    c.add_cookies(json.load(open(S+'/site/STATE.json'))['people']['owner']['cookies']); c.add_cookies([{'name':'social_try_names','value':'names','url':BASE}])
    p=c.new_page(); ownphone.frame(p); p.on('pageerror',lambda e: print('PAGE ERROR',str(e)[:300])); p.goto(BASE+'/p/'+P[key]); p.wait_for_function("() => { const n = document.querySelector('.skribl-name'); return n && !n.hidden && n._two; }"); p.wait_for_timeout(500)
    p.evaluate("() => { document.querySelector('.skribl-name').nextElementSibling._skriblInline.seek(1e9); }"); p.wait_for_timeout(3200)
    def shot(): ownphone.home_bar(p, scheme=='dark'); return Image.open(io.BytesIO(p.screenshot()))
    x,y=p.evaluate("() => { const r=document.querySelector('.skribl-name svg').getBoundingClientRect(); return [r.left+r.width/2, r.top+r.height/2]; }")
    im=shot(); put(im, int(FPS*1.1))
    def fly(ms, tail):
        for k in range(6): put(dot(im, x, y, (k+1)/6))
        p.evaluate("() => __hold()"); p.locator('.skribl-name').first.tap()
        for _ in range(80):
            p.wait_for_timeout(40); p.evaluate("() => __step(0)")
            if p.evaluate("() => !!document.querySelector('.skribl-lift')"): break
        for k in range(int(ms/1000*FPS)):
            p.evaluate("(ms) => __step(ms)", 1000/FPS); f=shot(); put(dot(f, x, y, max(0,1-k/7)) if k<7 else f)
        p.evaluate("() => __free()"); p.wait_for_timeout(600); f=shot(); put(f, int(FPS*tail)); return f
    A,B=[int(v) for v in os.environ.get('FILM_MS','3300,2050').split(',')]; im=fly(A, 2.0); im=fly(B, 1.2)
    b.close()
ff.stdin.close(); ff.wait(); print(n, 'frames', round(n/FPS,1), 's', os.path.getsize(out)//1024, 'KB')
