# build_plan11.py : merge amz011 + amz011r probes, map script beats -> shot keys by category, write amz011/plan.json (consumed by tools/plan_amz.py)
import json,os,re,soundfile as sf
E='amz011'
def rows(p):
    if not os.path.exists(p): return []
    return [l.rstrip('\n').split('\t') for l in open(p) if l.strip()]
pr={}
for p in ['amz011/probe/probe_main.tsv','amz011r/probe/probe.tsv']:
    for a in rows(p):
        if len(a)>=6 and a[5].startswith('http') and '/video-files/' in a[5]:
            m=re.search(r'/video-files/(\d+)/',a[5]); a[0]=m[1]
            if a[1].isdigit() and int(a[1])>0 and (a[0] not in pr or int(a[1])>int(pr[a[0]][1])): pr[a[0]]=a
open(f'{E}/probe/probe.tsv','w').write(''.join('\t'.join(a)+'\n' for a in pr.values()))
cand={}
for p in [f'{E}/candidates_main.txt','amz011r/candidates.txt']:
    for l in open(p):
        a=l.split()
        if len(a)==2 and a[1] not in cand and a[0] not in cand.values(): cand[a[1]]=a[0]
open(f'{E}/candidates.txt','w').write(''.join(f'{i} {k}\n' for k,i in cand.items()))
REJECT=set(re.sub(r'#.*','',open(f'{E}/reject.txt').read()).split())
USED=set(open(f'{E}/used_edl_ids.txt').read().split())
def ok(k):
    i=cand.get(k); a=pr.get(i)
    if not a or i in USED or k in REJECT: return False
    w,h,d=int(a[1]),int(a[2]),float(a[4] or 0)
    return w>h and w>=1920 and d>=5.5
def is4k(k): a=pr[cand[k]]; return int(a[1])>=3840 and int(a[2])>=2160
HD_OK=[k for k in cand if ok(k) and not is4k(k)]
def cat(k): return re.match(r'[a-z]+',k)[0]
bycat={}
for k in cand:
    if ok(k): bycat.setdefault(cat(k),[]).append(k)
for c in bycat: bycat[c].sort(key=lambda k:not is4k(k))
BK={}; bad=[]
for l in open(f'{E}/beats_keys.txt'):   # "P001 key key cat:rva ..." : explicit clips in order of preference
    a=l.split('#')[0].split()
    if not a: continue
    ks=[]
    for x in a[1:]:
        if x.startswith('cat:'): ks+=[k for k in bycat.get(x[4:],[]) if k not in ks]
        elif ok(x): ks.append(x)
        else: bad.append((a[0],x))
    BK[a[0]]=ks
print('unusable explicit keys',bad)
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
keys_by_sec={}; report=[]; budget={'ara12':14.0}; ptr={}
P_FALL=[k for k in bycat.get('rva',[])+bycat.get('uwr',[])]
for s in secs:
    span=s['t1']-s['t0']; n=max(1,round(span/6.5))
    while span/n>8: n+=1
    while n>1 and span/n<5: n-=1
    base=span/n; ks=[]
    sb=[b for b in beats if b['sec']==s['sec']]
    for j in range(n):
        a0=s['t0']+j*base; mid=a0+base/2
        b=min(sb,key=lambda b:0 if b['start']<=mid<=b['end']+GAP else min(abs(mid-b['start']),abs(mid-b['end'])))
        lst=BK[b['id']]
        def fits(k):
            a=pr[cand[k]]; sp=0.8 if int(a[3])>=50 else 1.0
            return budget.get(k,0.3)+base*sp <= float(a[4])-0.2
        def use(k):
            a=pr[cand[k]]; sp=0.8 if int(a[3])>=50 else 1.0; budget[k]=budget.get(k,0.3)+base*sp+0.5
        # beats_keys lists are in on-screen order: continue where this beat stopped, then its other clips, then neutral river shots
        p=ptr.get(b['id'],0); order=lst[p:]+lst[:p]
        k=next((x for x in order if fits(x) and x!=(ks[-1] if ks else None)),None)
        if k: ptr[b['id']]=lst.index(k)+1
        else:
            used_={cand[x] for x in budget}; print('FALLBACK',b['id']); k=next((x for x in P_FALL if cand[x] not in used_ and fits(x)),None) or next((x for x in P_FALL if fits(x)),None)
        if k is None: raise SystemExit(f'no clip left for {b["id"]}')
        use(k); ks.append(k); report.append((s['sec'],j,round(a0,1),b['id'],k))
    keys_by_sec[s['sec']]=ks
json.dump(report,open(f'{E}/beat_map.json','w'))
SECS=[s['sec'] for s in secs]
MUS={'COLD OPEN':'mountainking','THE HIDDEN RIVER':'moldau','NUMBER 7 THE VAMPIRE FISH':'mountainking','NUMBER 6 THE RIVER STINGRAY':'morning','NUMBER 5 THE ELECTRIC EEL':'scheherazade_sea',
 'NUMBER 4 THE ARAPAIMA':'moldau','NUMBER 3 THE BULL SHARK':'scheherazade_sea','WHAT REALLY HURTS PEOPLE':'beethoven6','NUMBER 2 THE PIRAIBA':'scheherazade_sea','NUMBER 1 THE LOST GIANT':'mountainking',
 'THE TWIST':'moldau','IS IT SAFE TO SWIM':'morning','ENDING':'moldau'}
CARD={'NUMBER 7 THE VAMPIRE FISH':['#7 THE VAMPIRE FISH','Payara'],'NUMBER 6 THE RIVER STINGRAY':['#6 RIVER STINGRAY','Potamotrygonidae'],'NUMBER 5 THE ELECTRIC EEL':['#5 ELECTRIC EEL','860 volts'],
 'NUMBER 4 THE ARAPAIMA':['#4 ARAPAIMA','Arapaima gigas'],'NUMBER 3 THE BULL SHARK':['#3 BULL SHARK','Carcharhinus leucas'],'NUMBER 2 THE PIRAIBA':['#2 PIRAIBA','The goliath catfish'],
 'NUMBER 1 THE LOST GIANT':['#1 PURUSSAURUS','The lost giant'],'THE TWIST':['THE TWIST',''],'IS IT SAFE TO SWIM':['IS IT SAFE TO SWIM?','']}
SFX={'COLD OPEN':[['heartbeat',1.5,0.35],['splash',1.6,0.5],['impact',12.0,0.3]],'NUMBER 1 THE LOST GIANT':[['impact',0.3,0.3]],'NUMBER 4 THE ARAPAIMA':[['splash',18.55,0.6]],'NUMBER 5 THE ELECTRIC EEL':[['zap',13.9,0.4],['thunder',27.2,0.5],['zap',54.0,0.4]]}
LBL=dict(l.rstrip('\n').split('\t') for l in open(f'{E}/labels.tsv') if '\t' in l)
notes={k:(LBL.get(k) or LBL.get(cat(k)+'*')) for k in cand}; notes={k:v for k,v in notes.items() if v and v!='-'}
ch=[SECS[:3],SECS[3:6],SECS[6:9],SECS[9:]]
P=dict(name='AMAZON_EP011_RIVER_MONSTERS',sections={s:dict(keys=keys_by_sec[s],card=CARD.get(s),music=MUS[s],amb=[['river',0.8]],sfx=SFX.get(s,[])) for s in SECS},
       fallback=P_FALL[:10],chapters=ch,stand_in=[],hd_ok=HD_OK,notes=notes,min_start={'drk6':1.4,'ara12':14.0})
json.dump(P,open(f'{E}/plan.json','w'),indent=1)
sl=dict(l.rstrip('\n').split('\t')[:2] for l in open(f'{E}/slugs.tsv') if '\t' in l)
for r in report: print(r[2],r[3],r[4],'4K' if is4k(r[4]) else 'HD',sl.get(cand[r[4]],'')[:50],'|',notes.get(r[4],''))
print('total',round(total,1),'shots',len(report),'hd',sum(1 for r in report if not is4k(r[4])),'reused',len(report)-len({r[4] for r in report}))
