# thumb.py IN.jpg OUT.jpg "BIG LINE|SECOND LINE" [x,y,w crop in source px] [tl|bl|tr|br] [TAG]
import sys
from PIL import Image,ImageDraw,ImageFont,ImageEnhance,ImageFilter
i,o,txt=sys.argv[1:4]; crop=sys.argv[4] if len(sys.argv)>4 else ''; pos=sys.argv[5] if len(sys.argv)>5 else 'bl'; tag=sys.argv[6] if len(sys.argv)>6 else ''
im=Image.open(i).convert('RGB')
if crop and crop!='-':
    x,y,w=map(int,crop.split(',')); im=im.crop((x,y,x+w,y+w*9//16))
im=im.resize((1920,1080),Image.LANCZOS); im=ImageEnhance.Color(im).enhance(1.25); im=ImageEnhance.Contrast(im).enhance(1.1)
F='/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'
import os
if not os.path.exists(F): F='/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'
L=txt.split('|'); d=ImageDraw.Draw(im); fs=[]
for k,l in enumerate(L):
    s=260
    while d.textlength(l,font=ImageFont.truetype(F,s))>(1240 if len(L)>1 else 1700): s-=4
    fs.append(ImageFont.truetype(F,s))
hs=[int(f.size*0.98) for f in fs]; H=sum(hs)
y=60 if pos[0]=='t' else 1080-H-70
sh=Image.new('L',im.size,0); sd=ImageDraw.Draw(sh); yy=y; P=[]
for l,f,h in zip(L,fs,hs):
    w=d.textlength(l,font=f); x=70 if pos[1]=='l' else 1920-70-w
    P.append((x,yy,l,f)); sd.text((x+6,yy+10),l,font=f,fill=255,stroke_width=26,stroke_fill=255); yy+=h
sh=sh.filter(ImageFilter.GaussianBlur(24)).point(lambda v:int(v*0.72)); im.paste((0,0,0),mask=sh); d=ImageDraw.Draw(im)
for k,(x,yy,l,f) in enumerate(P): d.text((x,yy),l,font=f,fill=('#FFD400' if k==len(P)-1 and len(P)>1 else 'white'),stroke_width=7,stroke_fill='black')
if tag:
    f=ImageFont.truetype(F,64); w=d.textlength(tag,font=f); X=1920-w-110 if pos[1]=='l' else 60; Y=56; d.rectangle((X,Y,X+w+50,Y+92),fill='#D0021B'); d.text((X+25,Y+8),tag,font=f,fill='white')
q=93
while True:
    im.save(o,quality=q); 
    if os.path.getsize(o)<1900000: break
    q-=4
print(o,os.path.getsize(o))
