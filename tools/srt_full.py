# srt_full.py EP FULLDIR OUT.srt : subtitles from EP/script.txt + FULLDIR/timeline.json (2 lines of ~42 characters, timed by length inside each paragraph)
import json,sys,textwrap
E,F,O=sys.argv[1:4]; X={l.split('|',2)[0]:l.rstrip('\n').split('|',2)[2] for l in open(f'{E}/script.txt') if l[0]=='P'}
f=lambda t:f'{int(t//3600):02d}:{int(t%3600//60):02d}:{int(t%60):02d},{int(t%1*1000):03d}'
n=0; out=[]
for b in json.load(open(f'{F}/timeline.json'))['beats']:
    L=textwrap.wrap(X[b['id']],42); G=['\n'.join(L[i:i+2]) for i in range(0,len(L),2)]; tot=sum(map(len,G)); t=b['start']
    for g in G:
        d=b['dur']*len(g)/tot; n+=1; out.append(f'{n}\n{f(t)} --> {f(t+d-0.05)}\n{g}\n'); t+=d
open(O,'w').write('\n'.join(out)); print(n)
