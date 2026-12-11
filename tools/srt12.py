import json,re
T=json.load(open('ep12/timeline.json'))
def ts(x): h=int(x//3600); m=int(x%3600//60); s=x%60; return f"{h:02d}:{m:02d}:{int(s):02d},{int((s-int(s))*1000):03d}"
out=[]; n=0
for b in T['beats']:
    if b['id']=='BREATH': continue
    sents=re.split(r'(?<=[.!?…])\s+',b['text'].strip())
    chunks=[]
    for s in sents:
        w=s.split()
        while len(w)>16:
            chunks.append(' '.join(w[:12])); w=w[12:]
        if w: chunks.append(' '.join(w))
    L=sum(len(c) for c in chunks); t=b['start']
    for c in chunks:
        d=b['dur']*len(c)/L; n+=1; out.append(f"{n}\n{ts(t)} --> {ts(t+d-0.05)}\n{c}\n"); t+=d
open('ep12/subtitles_en.srt','w').write('\n'.join(out)); print(n,'cues')
