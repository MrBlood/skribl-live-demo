import json,sys
from PIL import Image
O='/tmp/flip-rig/owner/'
for scheme in ('light','dark'):
    ms=json.load(open(O+f'film-{scheme}.json')); fr=[]
    for k in range(len(ms)): fr.append(Image.open(O+f'film-{scheme}-{k:03d}.png').convert('RGB').resize((482,974),Image.LANCZOS))
    # one palette for the whole film, made of a frame with everything on it and one in the middle of the glide
    m=Image.new('RGB',(482*3,974)); m.paste(fr[0],(0,0)); m.paste(fr[6],(482,0)); m.paste(fr[25],(964,0)); pal=m.quantize(255,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE)
    q=[f.quantize(palette=pal,dither=Image.Dither.NONE) for f in fr]
    q[0].save(O+f'glide-{scheme}.gif',save_all=True,append_images=q[1:],duration=ms,loop=0,optimize=False)
    import os; print(scheme,len(q),os.path.getsize(O+f'glide-{scheme}.gif'))
# a look at it: eight moments
fr=[Image.open(O+f'film-light-{k:03d}.png').convert('RGB').resize((301,609),Image.LANCZOS) for k in (0,2,4,7,11,25,27,30,34,50)]
s=Image.new('RGB',(306*5,614*2),'white')
for i,f in enumerate(fr): s.paste(f,((i%5)*306,(i//5)*614))
s.save(O+'film-look.png')
