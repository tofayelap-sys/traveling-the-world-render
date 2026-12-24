# plan_chn.py : writes chn01/plan.json from the compact section table below. Keys are in narration order.
# Line: section | card title / sub | music | keys (prefix abbreviations in AB)
import re,json,sys
AB={}
def ex(t):
    m=re.match(r'([a-z_]+?)(\d+)$',t); return AB.get(m[1],m[1])+m[2] if m else t
T=open('chn01/plan_table.txt').read().split('\n'); S={}; chs=[]
for l in T:
    if not l.strip() or l[0]=='#': continue
    sec,card,mus,keys=[x.strip() for x in l.split('|')]
    d=dict(keys=[ex(k) for k in keys.split()],music=mus)
    if card: a,_,b=card.partition(' / '); d['card']=[a.strip(),b.strip()]
    S[sec]=d
for i in range(1,8): chs.append([s for s in S if s.startswith(f'P{i} ')])
W=json.load(open('chn01/plan_misc.json'))
hd=[]
pr={l.split('\t')[0]:l.split('\t') for l in open('chn01/probe/probe.tsv')}
k2={l.split()[1]:l.split()[0] for l in open('chn01/candidates.txt') if len(l.split())>1}
allk={k for d in S.values() for k in d['keys']}
FB=[ex(k) for k in W['fallback'].split()]
for k in sorted(allk|set(FB)):
    if k not in k2: print('UNKNOWN',k); continue
    p=pr.get(k2[k])
    if not p: print('NOPROBE',k); continue
    if int(p[1])<3840: hd.append(k)
notes={}
for g,txt in W['notes']:
    for k in g.split(): notes[ex(k)]=txt
json.dump(dict(name='CHINA_4K',reserve={},reuse=bool(W.get('reuse')),max_reuse=W.get('max_reuse',1),cy=W.get('cy',{}),shot_len=W.get('shot_len',{}),start=W.get('start',{}),sections=S,fallback=FB,hd_ok=hd,notes=notes,chapters=chs),open('chn01/plan.json','w'),indent=1)
print('sections',len(S),'keys',len(allk),'hd',len(hd))
