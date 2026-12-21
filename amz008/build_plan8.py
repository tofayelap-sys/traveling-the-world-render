# build_plan8.py : merge probes, map script beats -> shot keys (group tokens), write amz008/plan.json for tools/plan_amz.py
import json,os,re,soundfile as sf
E='amz008'
def rows(p): return [l.rstrip('\n').split('\t') for l in open(p) if l.strip()] if os.path.exists(p) else []
pr={}
for p in ['amz008/probe/probe_main.tsv' if os.path.exists('amz008/probe/probe_main.tsv') else 'amz008/probe/probe.tsv','amz008r/probe/probe.tsv','amz008p/probe/probe.tsv']:
    for a in rows(p):
        if len(a)<6: continue
        m=re.search(r'/video-files/(\d+)/',a[5]); i=a[0] if (a[0].startswith('px') or not m) else m.group(1)
        if a[1].isdigit() and int(a[1])>0 and a[5].startswith('http'):
            a[0]=i
            if i not in pr or int(a[1])>int(pr[i][1]): pr[i]=a
if not os.path.exists('amz008/probe/probe_main.tsv'): os.rename('amz008/probe/probe.tsv','amz008/probe/probe_main.tsv')
open(f'{E}/probe/probe.tsv','w').write(''.join('\t'.join(a)+'\n' for a in pr.values()))
cand={}
for l in open(f'{E}/candidates.txt'):
    a=l.split()
    if len(a)>=2: cand[a[1]]=a[0]
USED=set(open(f'{E}/used_edl_ids.txt').read().split())
REJECT=set(open(f'{E}/reject.txt').read().split()) if os.path.exists(f'{E}/reject.txt') else set()
def info(k):
    a=pr.get(cand.get(k)); 
    return (int(a[1]),int(a[2]),float(a[4] or 0)) if a else (0,0,0)
def ok(k):
    i=cand.get(k)
    if not i or i in USED or k in REJECT: return False
    w,h,d=info(k)
    return w>h and w>=1920 and d>=5.5
HD_OK=[k for k in cand if ok(k) and info(k)[0]<3840]
G={'DF':['pdf2','pdf4','pdf1'],
   'TF':['pdf5','ret1','pdf8','ret2','pdf6','pdf10','pdf9','pdf7','pdf3'],
   'CF':['frg2','frg17','frg9','frg20','frg24','frg12','frg4','pdf12','frg3','frg13','frg16','pdf11','pdf14','frg1','frg7','frg8','frg14','frg26','frg29','pdf13','frg27'],
   'ANT':[k for k in cand if re.match(r'(ant|ter|mil)\d',k)],'BTL':[k for k in cand if k.startswith('btl')],
   'FOR':[k for k in cand if k.startswith('for')],'RN':[k for k in cand if k.startswith('rn')],'AER':[k for k in cand if k.startswith('aer')],
   'COL':[k for k in cand if k.startswith('col')],'BRM':[k for k in cand if k.startswith('brm')],'HUN':[k for k in cand if k.startswith('hun')],
   'LAB':[k for k in cand if k.startswith('lab')],'DEF':[k for k in cand if k.startswith('def')],'TAD':[k for k in cand if k.startswith('tad')]}
def expand(t): return G.get(t,[t])
BK={}
for l in open(f'{E}/beats_keys.txt'):
    a=l.split(); BK[a[0]]=[k for t in a[1:] for k in expand(t) if ok(k)]
LEAD,GAP,SECGAP,TAIL=2.5,0.75,1.7,7.0
beats=[];t=LEAD;prev=None
for l in open(f'{E}/script.txt'):
    if not l.startswith('P'): continue
    pid,sec,_=l.rstrip('\n').split('|',2)
    if prev and sec!=prev: t+=SECGAP-GAP
    d=sf.info(f'{E}/tts/{pid}.wav').duration
    beats.append(dict(id=pid,sec=sec,start=t,end=t+d)); t+=d+GAP; prev=sec
total=t-GAP+TAIL
secs=[]
for b in beats:
    if not secs or secs[-1]['sec']!=b['sec']: secs.append(dict(sec=b['sec'],t0=b['start']))
for i,s in enumerate(secs): s['t0']=0 if i==0 else s['t0']-0.6
for i,s in enumerate(secs): s['t1']=secs[i+1]['t0'] if i+1<len(secs) else total
keys_by_sec={}; report=[]; budget={}
P_FALL=[k for k in G['FOR']+G['RN'] if ok(k)]
for s in secs:
    span=s['t1']-s['t0']; n=max(1,round(span/6.5))
    while span/n>8: n+=1
    while n>1 and span/n<5: n-=1
    base=span/n; ks=[]; ptr={}
    sb=[b for b in beats if b['sec']==s['sec']]
    for j in range(n):
        a0=s['t0']+j*base; mid=a0+base/2
        b=min(sb,key=lambda b:0 if b['start']<=mid<=b['end']+GAP else min(abs(mid-b['start']),abs(mid-b['end'])))
        lst=BK[b['id']] or [k for bb in sb for k in BK[bb['id']]]
        def sp(k): return 0.8 if int(pr[cand[k]][3])>=50 else 1.0
        def fits(k): return budget.get(k,0.3)+base*sp(k) <= float(pr[cand[k]][4])-0.2
        def use(k): budget[k]=budget.get(k,0.3)+base*sp(k)+0.5
        p0=ptr.get(b['id'],0); order=[lst[(p0+x)%len(lst)] for x in range(len(lst))] if lst else []
        if ks and len(order)>1 and order[0]==ks[-1]: order=order[1:]+order[:1]
        nb=[k for bb in sorted(sb,key=lambda bb:abs(bb['start']-b['start'])) for k in BK[bb['id']]]
        k=None
        for pool in (order,nb,P_FALL):
            c=[x for x in pool if fits(x) and x not in ks[-3:]]
            if c: c.sort(key=lambda x:budget.get(x,0)); k=c[0]; break
        if k is None: k=next((x for x in order+nb+P_FALL if fits(x)),None)
        if k is None: raise SystemExit(f'no clip left for {b["id"]}')
        use(k); ptr[b['id']]=p0+1
        ks.append(k); report.append((s['sec'],j,round(a0,1),b['id'],k))
    keys_by_sec[s['sec']]=ks
json.dump(report,open(f'{E}/beat_map.json','w'))
MUS={'COLD OPEN':'saintsaens_bacchanale','A FAMILY OF JEWELS':'mend_italian','WHY SO COLORFUL':'mend_italian','THE MOST POISONOUS FROG':'saintsaens_bacchanale',
     'WHERE THE POISON COMES FROM':'borodin_dances','THE DART HUNTERS':'borodin_dances','CAN YOU TOUCH ONE':'saintsaens_bacchanale','DEVOTED PARENTS':'tchaik5',
     'THE MIMIC':'tchaik5','WHAT EATS POISON DART FROGS':'borodin_dances','FROM POISON TO MEDICINE':'nocturne','ARE THEY ENDANGERED':'nocturne','THE TWIST':'saintsaens_bacchanale','ENDING':'tchaik5'}
CARD={'A FAMILY OF JEWELS':['A FAMILY OF JEWELS','About 200 species · Dendrobatidae'],'WHY SO COLORFUL':['WHY SO COLORFUL?','Aposematic coloration'],
      'THE MOST POISONOUS FROG':['THE MOST POISONOUS FROG','Golden poison frog · Phyllobates terribilis'],'WHERE THE POISON COMES FROM':['WHERE DOES THE POISON COME FROM?','Ants · mites · termites'],
      'THE DART HUNTERS':['WHY "DART" FROGS?','Emberá blowgun hunters, Colombia'],'CAN YOU TOUCH ONE':['CAN YOU TOUCH ONE?',''],'DEVOTED PARENTS':['DEVOTED PARENTS','Tadpoles carried on the back'],
      'THE MIMIC':['THE MIMIC','Ranitomeya imitator · eastern Peru'],'WHAT EATS POISON DART FROGS':['WHAT EATS THEM?','Erythrolamprus epinephalus'],
      'FROM POISON TO MEDICINE':['FROM POISON TO MEDICINE','Epibatidine'],'ARE THEY ENDANGERED':['ARE THEY ENDANGERED?',''],'THE TWIST':['THE TWIST',''],'ENDING':None,'COLD OPEN':None}
SFX={'COLD OPEN':[['impact',0.4,0.35]],'THE MOST POISONOUS FROG':[['heartbeat',30,0.45]],'THE TWIST':[['impact',0.3,0.3]]}
notes={}
for k in G['TF']: notes[k]='Illustrative: a rainforest tree frog, not a poison dart frog'
for k in G['CF']: notes[k]='Illustrative: another frog species'
for k in ['pdf2','pdf4','pdf1']: notes[k]='Poison dart frog (captive or wild, species not confirmed by source)'
notes.update({'hun1':'Illustrative: not Emberá hunters','hun2':'Illustrative: not Emberá hunters'})
P=dict(name='AMAZON_EP008_POISON_DART_FROGS',sections={s['sec']:dict(keys=keys_by_sec[s['sec']],card=CARD.get(s['sec']),music=MUS[s['sec']],amb=[['forest_day',0.9]],sfx=SFX.get(s['sec'],[])) for s in secs},
       fallback=P_FALL[:10],
       chapters=[['COLD OPEN','A FAMILY OF JEWELS','WHY SO COLORFUL'],['THE MOST POISONOUS FROG','WHERE THE POISON COMES FROM','THE DART HUNTERS'],['CAN YOU TOUCH ONE','DEVOTED PARENTS','THE MIMIC'],['WHAT EATS POISON DART FROGS','FROM POISON TO MEDICINE','ARE THEY ENDANGERED','THE TWIST','ENDING']],
       stand_in=G['TF']+G['CF']+['hun1','hun2'],hd_ok=HD_OK,notes=notes)
json.dump(P,open(f'{E}/plan.json','w'),indent=1)
print('beats with no usable key:',[b for b,v in BK.items() if not v])
from collections import Counter
print('total',round(total,1),'shots',len(report),'HD shots',sum(1 for r in report if r[4] in HD_OK),'distinct',len(set(r[4] for r in report)))
print(Counter(re.sub(r'\d','',r[4]) for r in report))
