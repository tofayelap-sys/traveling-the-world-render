# build_plan12.py : merge amz012 + amz012r + amz012s probes, map script beats -> shot keys by category, write amz012/plan.json (consumed by tools/plan_amz.py)
import json,os,re,soundfile as sf
E='amz012'
def rows(p):
    if not os.path.exists(p): return []
    return [l.rstrip('\n').split('\t') for l in open(p) if l.strip()]
pr={}
for p in [f'{E}/probe/probe_main.tsv','amz012r/probe/probe.tsv','amz012s/probe/probe.tsv','amz012p/probe/probe.tsv']:
    for a in rows(p):
        if len(a)<6 or not a[5].startswith('http'): continue
        m=re.search(r'/video-files/(\d+)/',a[5])
        if m: a[0]=m[1]
        elif 'pixabay.com' not in a[5]: continue
        if a[1].isdigit() and int(a[1])>0 and (a[0] not in pr or int(a[1])>int(pr[a[0]][1])): pr[a[0]]=a
open(f'{E}/probe/probe.tsv','w').write(''.join('\t'.join(a)+'\n' for a in pr.values()))
cand={}
for p in [f'{E}/candidates_main.txt','amz012r/candidates.txt','amz012s/candidates.txt','amz012p/candidates.txt']:
    for l in open(p):
        a=l.split()
        if len(a)>=2 and a[1] not in cand and a[0] not in cand.values(): cand[a[1]]=a[0]
open(f'{E}/candidates.txt','w').write(''.join(f'{i} {k}\n' for k,i in cand.items()))
sl0={}
for p in [f'{E}/slugs_main.tsv','amz012r/slugs.tsv','amz012s/slugs.tsv','amz012p/slugs.tsv']:
    for l in open(p):
        a=l.rstrip('\n').split('\t')
        if len(a)>1 and a[1]: sl0.setdefault(a[0],a[1])
open(f'{E}/slugs.tsv','w').write(''.join(f'{k}\t{v}\n' for k,v in sl0.items() if k in cand.values()))
STARTS=json.load(open(f'{E}/starts.json'))
REJECT=set(re.sub(r'#.*','',open(f'{E}/reject.txt').read()).split())
USED=set(open(f'{E}/used_edl_ids.txt').read().split())-{'16067332'}  # EP001 used 0-21 s of this clip; EP012 starts at 21 s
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
keys_by_sec={}; report=[]; budget={}; ptr={}
P_FALL=[k for k in bycat.get('rva',[])+bycat.get('xaer',[])]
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
            return budget.get(k,STARTS.get(k,0.3))+base*sp <= float(a[4])-0.2
        def use(k):
            a=pr[cand[k]]; sp=0.8 if int(a[3])>=50 else 1.0; budget[k]=budget.get(k,STARTS.get(k,0.3))+base*sp+0.1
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
MUS={'COLD OPEN':'saintsaens_bacchanale','WHAT IS A PIRANHA':'borodin_steppes','THE TEETH':'brahms1','THE PRESIDENT AND THE COW':'hebrides','WHAT DO PIRANHAS EAT':'borodin_steppes',
 'CAN PIRANHAS EAT A HUMAN':'nocturne','WHY PIRANHAS BITE':'brahms1','WHAT PIRANHAS FEAR':'hebrides','PIRANHAS BARK':'saintsaens_bacchanale','CAN YOU SWIM WITH PIRANHAS':'borodin_steppes','THE TWIST':'hebrides','ENDING':'borodin_steppes'}
CARD={'WHAT IS A PIRANHA':['WHAT IS A PIRANHA?',''],'THE TEETH':['THE TEETH','320 newtons'],'THE PRESIDENT AND THE COW':['THE PRESIDENT AND THE COW','Brazil, 1913'],'WHAT DO PIRANHAS EAT':['WHAT DO PIRANHAS EAT?',''],
 'CAN PIRANHAS EAT A HUMAN':['CAN PIRANHAS EAT A HUMAN?',''],'WHY PIRANHAS BITE':['WHY PIRANHAS BITE','Rosario, Christmas Day 2013'],'WHAT PIRANHAS FEAR':['WHAT PIRANHAS FEAR',''],'PIRANHAS BARK':['PIRANHAS BARK',''],
 'CAN YOU SWIM WITH PIRANHAS':['CAN YOU SWIM WITH PIRANHAS?',''],'THE TWIST':['THE TWIST','']}
SFX={'COLD OPEN':[['heartbeat',1.5,0.35],['impact',10.6,0.3]],'THE PRESIDENT AND THE COW':[['impact',0.3,0.25]],'WHY PIRANHAS BITE':[['impact',0.3,0.3]],'CAN YOU SWIM WITH PIRANHAS':[['splash',30.0,0.6]]}
LBL=dict(l.rstrip('\n').split('\t') for l in open(f'{E}/labels.tsv') if '\t' in l)
notes={k:(LBL.get(k) or LBL.get(cat(k)+'*')) for k in cand}; notes={k:v for k,v in notes.items() if v and v!='-'}
ch=[SECS[:3],SECS[3:6],SECS[6:8],SECS[8:]]
P=dict(name='AMAZON_EP012_PIRANHAS',sections={s:dict(keys=keys_by_sec[s],card=CARD.get(s),music=MUS[s],amb=[['river',0.8]],sfx=SFX.get(s,[])) for s in SECS},
       fallback=P_FALL[:10],chapters=ch,stand_in=[],pad=0.1,starts=STARTS,hd_ok=HD_OK,notes=notes)
json.dump(P,open(f'{E}/plan.json','w'),indent=1)
sl=dict(l.rstrip('\n').split('\t')[:2] for l in open(f'{E}/slugs.tsv') if '\t' in l)
for r in report: print(r[2],r[3],r[4],'4K' if is4k(r[4]) else 'HD',sl.get(cand[r[4]],'')[:50],'|',notes.get(r[4],''))
print('total',round(total,1),'shots',len(report),'hd',sum(1 for r in report if not is4k(r[4])),'reused',len(report)-len({r[4] for r in report}))
