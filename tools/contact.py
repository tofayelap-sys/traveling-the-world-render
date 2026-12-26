"""contact.py EP OUTDIR : compact contact sheets (middle frame, key, seconds, 4K/HD) of the probed landscape clips"""
import sys,os
from PIL import Image,ImageDraw,ImageFont
ep,out=sys.argv[1:3]; os.makedirs(out,exist_ok=True)
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',15)
key={l.split()[0]:l.split()[1] for l in open(f'{ep}/candidates.txt') if l[0]!='#'}
P={}
for l in open(f'{ep}/probe/probe.tsv'):
    a=l.rstrip('\n').split('\t')
    if int(a[1])>int(a[2]) and int(a[1])>=1920 and float(a[4] or 0)>=4.8: P[a[0]]=(int(a[1]),float(a[4]))
L=[i for i in key if i in P and os.path.exists(f'{ep}/probe/f/{i}.jpg')]
N=54;print(len(L))
for s in range(0,len(L),N):
    S=Image.new('RGB',(1920,1620))
    for j,i in enumerate(L[s:s+N]):
        im=Image.open(f'{ep}/probe/f/{i}.jpg'); w=im.width//3
        f=im.crop((w,0,2*w,im.height)).resize((320,180)); x,y=j%6*320,j//6*180; S.paste(f,(x,y))
        t=f"{key[i]} {P[i][1]:.0f}s{'' if P[i][0]>=3840 else ' HD'}"; d=ImageDraw.Draw(S); b=d.textbbox((x+3,y+2),t,F); d.rectangle(b,fill='black'); d.text((x+3,y+2),t,'yellow',F)
    S.save(f'{out}/c{s//N:02d}.jpg',quality=82)
