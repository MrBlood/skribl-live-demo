"""The owner's pictures: Apple's iPhone (light over dark: the pages, writing, the styles), and a desk, one over another."""
from PIL import Image, ImageDraw, ImageFont
import glob
S='/tmp/flip-rig/'; O=S+'owner/'
F=[f for f in glob.glob('/usr/share/fonts/**/*.[to]tf',recursive=True) if 'Inter' in f]
def font(n): return ImageFont.truetype(F[0] if F else '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',n)
def rounded(im,r):
    m=Image.new('L',im.size,0); ImageDraw.Draw(m).rounded_rectangle((0,0,im.width-1,im.height-1),r,fill=255); im.putalpha(m); return im
P=S+(__import__('sys').argv[1] if len(__import__('sys').argv)>1 else 'phonepics2')+'/big-'; cols=(('a1-pad','Flip'),('a4-typed','Bloob pressed, and writing'),('a5-styles','Its styles'),('a11-bloob','Done')); w,g=560,28
h=round(1748*w/804); s=Image.new('RGB',(len(cols)*(w+g)+g,2*(h+g)+g+58),(236,233,245)); d=ImageDraw.Draw(s)
for i,(n,t) in enumerate(cols):
    d.text((g+i*(w+g)+w/2,g+22),t,font=font(27),fill=(40,36,60),anchor='mm')
    for k,x in enumerate(('','-dark')):
        try: im=Image.open(P+n+x+'.jpg').convert('RGB').resize((w,h),Image.LANCZOS)
        except FileNotFoundError: print('no',n+x); continue
        im=rounded(im.convert('RGBA'),56); s.paste(im,(g+i*(w+g),58+g+k*(h+g)),im)
s.save(O+'flip-iphone.png'); print(s.size)
rows=(('desk-light-now','Now'),('desk-light-flip','With its two tabs'),('desk-light-bloob','Bloob pressed'),('desk-dark-bloob','The same in dark')); w=1280; h=round(900*w/1440); s=Image.new('RGB',(w+2*g,len(rows)*(h+62)+g),(236,233,245)); d=ImageDraw.Draw(s)
for i,(n,t) in enumerate(rows):
    y=i*(h+62)+62; d.text((g+6,y-28),t,font=font(30),fill=(40,36,60),anchor='lm'); im=rounded(Image.open(O+n+'.png').convert('RGBA').resize((w,h),Image.LANCZOS),22); s.paste(im,(g,y),im)
s.save(O+'flip-desk.png'); print(s.size)
