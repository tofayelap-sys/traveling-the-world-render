# seo_full.py DIR : DIR/seo_cfg.json {title,intro,outro,hashtags,credits,tags,rename:{SEC:name},skip:[SEC]} + DIR/timeline.json -> DIR/upload.json, DIR/seo.md, DIR/full.srt
import json,sys,re
D=sys.argv[1]; C=json.load(open(f'{D}/seo_cfg.json')); T=json.load(open(f'{D}/timeline.json'))
def ts(x): x=int(x); return f'{x//3600}:{x%3600//60:02d}:{x%60:02d}' if T['total']>=3600 else f'{x//60}:{x%60:02d}'
ch=[]
for s in T['sections']:
    if s['sec'] in C.get('skip',[]): continue
    n=C.get('rename',{}).get(s['sec']) or re.sub(r"'S\b","'s",s['sec'].split(' ',1)[1].title())
    if ch and s['t0']-ch[-1][0]<20: continue
    ch.append((s['t0'],n))
ch[0]=(0,ch[0][1])
desc='\n\n'.join(x for x in [C['intro'],'CHAPTERS\n'+'\n'.join(f'{ts(a)} {b}' for a,b in ch),C.get('outro',''),C['hashtags'],C['credits']] if x)
n=len(desc.encode()); print('title',len(C['title']),'desc bytes',n,'chapters',len(ch)); assert len(C['title'])<=100 and n<=5000
tl=sum(len(t)+(2 if ' ' in t else 0)+1 for t in C['tags']); print('tags',tl); assert tl<=500
json.dump(dict(title=C['title'],description=desc,tags=C['tags']),open(f'{D}/upload.json','w'),indent=1,ensure_ascii=False)
open(f'{D}/seo.md','w').write(f"# {C['title']}\n\n## Description\n\n```\n{desc}\n```\n\n## Tags\n\n{', '.join(C['tags'])}\n\n## Pinned comment\n\n{C.get('pinned','')}\n")
