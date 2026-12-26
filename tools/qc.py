# qc.py EP CH FILE : EP/qc/chN_k.jpg (one frame per shot) and EP/qc/chN.txt (cuts INSIDE a shot, black, length)
import json,subprocess,sys,re,os
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont
e,c,F=sys.argv[1:4]; S=json.load(open(f'{e}/edl_ch{c}.json'))['shots']; os.makedirs(f'{e}/qc',exist_ok=True); os.makedirs('/tmp/z',exist_ok=True)
t=0;B=[]
for s in S: B.append((t,s)); t+=round(s['dur']*25)/25
def g(a):
    i,(x,s)=a;o=f'/tmp/z/{c}_{i}.png'
    subprocess.run(['ffmpeg','-v','error','-y','-ss',f"{x+s['dur']*.6:.2f}",'-i',F,'-frames:v','1','-vf','scale=240:135',o]);return o
with ThreadPoolExecutor(4) as ex: O=list(ex.map(g,enumerate(B)))
f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',11);N=80
for old in [x for x in os.listdir(f'{e}/qc') if x.startswith(f'ch{c}_')]: os.remove(f'{e}/qc/{old}')
for n in range(0,len(O),N):
    I=Image.new('RGB',(1920,1350)); d=ImageDraw.Draw(I)
    for j,o in enumerate(O[n:n+N]):
        x,y=j%8*240,j//8*135
        if os.path.exists(o): I.paste(Image.open(o).convert('RGB'),(x,y))
        T=B[n+j][1]['pid']+' '+B[n+j][1]['key']; d.rectangle((x,y,x+len(T)*7+4,y+13),fill='black'); d.text((x+2,y),T,fill='yellow',font=f)
    I.save(f'{e}/qc/ch{c}_{n//N}.jpg',quality=80)
r=subprocess.run(['ffmpeg','-nostats','-i',F,'-an','-vf',"scale=160:90,blackdetect=d=0.2:pix_th=0.06,select='gt(scene,0.2)',showinfo",'-f','null','-'],capture_output=True,text=True).stderr
L=[]
for x in map(float,re.findall(r'pts_time:([\d.]+)',r)):
    a,s=[(a,s) for a,s in B if a<=x+.02][-1]
    if min(abs(x-a) for a,_ in B)>.15 and x<t-.2: L.append(f"INCUT {s['pid']} {s['key']} shot@{a:.1f} cut+{x-a:.2f} of {s['dur']} start {s['start']}")
L+=['BLACK '+l.split('] ')[-1] for l in r.splitlines() if 'black_start' in l]
D=subprocess.run(['ffprobe','-v','error','-show_entries','format=duration,size','-of','csv=p=0',F],capture_output=True,text=True).stdout.strip()
open(f'{e}/qc/ch{c}.txt','w').write('\n'.join([f'ch{c} plan {t:.2f} file {D}']+L)+'\n'); print('\n'.join(L))
