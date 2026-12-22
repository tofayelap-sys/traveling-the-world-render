# build_plan19.py : one explicit clip per shot slot. amz020/slots.txt "n key [source_start]" -> amz020/plan.json (for tools/plan_amz.py)
# keys come from amz020 + amz020r candidates, a raw id from pool.tsv, or commons_windows.tsv (key id url W H fps dur)
import json,os,re,soundfile as sf
E='amz020'
rows=lambda p:[l.rstrip('\n').split('\t') for l in open(p) if l.strip()] if os.path.exists(p) else []
pr={};cand={};sl={}
main=f'{E}/probe/probe_main.tsv'
if not os.path.exists(main): os.rename(f'{E}/probe/probe.tsv',main); os.rename(f'{E}/candidates.txt',f'{E}/candidates_main.txt'); os.rename(f'{E}/slugs.tsv',f'{E}/slugs_main.tsv')
for p in [main,'amz020r/probe/probe.tsv','amz020s/probe/probe.tsv','amz020t/probe/probe.tsv','amz020u/probe/probe.tsv',f'{E}/pool.tsv',f'{E}/reuse.tsv']:
    for a in rows(p):
        if len(a)<6 or not a[5].startswith('http'): continue
        m=re.search(r'/video-files/(\d+)/',a[5]); i=m[1] if m else a[0]
        if a[1].isdigit() and int(a[1])>0 and (i not in pr or float(pr[i][4] or 0)<=0): pr[i]=[i]+a[1:6]
        cand[i]=i
        if p.endswith(('pool.tsv','reuse.tsv')) and len(a)>6: sl.setdefault(i,a[6])
for p in [f'{E}/candidates_main.txt','amz020r/candidates.txt']:
    for l in (open(p) if os.path.exists(p) else []):
        a=l.split()
        if len(a)>=2: cand[a[1]]=a[0]
for p in [f'{E}/slugs_main.tsv',f'{E}/slugs_extra.tsv','amz020r/slugs.tsv','amz020s/slugs.tsv']:
    for a in rows(p):
        if len(a)>1 and a[1]: sl[a[0]]=a[1]
for a in rows(f'{E}/commons_windows.tsv'): cand[a[0]]=a[1]; pr[a[1]]=[a[1],a[3],a[4],a[5],a[6],a[2]]; sl[a[1]]=a[7]
for i in [i for i in sl if '/' in sl[i]]: sl[i]=''
USED=set(open(f'{E}/used_edl_ids.txt').read().split())
REAL={a[0] for a in rows(f'{E}/reuse.tsv')}   # unshown windows of clips used in earlier episodes, disclosed in 06/08b
SLOW={'px353790','11354912'}   # short clips played at 0.8 speed
LEAD,GAP,SECGAP,TAIL=2.5,0.75,1.7,7.0
beats=[];t=LEAD;prev=None
for l in open(f'{E}/script.txt'):
    if not l.startswith('P'): continue
    pid,sec,_=l.rstrip('\n').split('|',2)
    if prev and sec!=prev: t+=SECGAP-GAP
    d=sf.info(f'{E}/tts/{pid}.wav').duration
    beats.append(dict(id=pid,sec=sec,start=t,end=t+d)); t+=d+GAP; prev=sec
total=t-GAP+TAIL; secs=[]
for b in beats:
    if not secs or secs[-1]['sec']!=b['sec']: secs.append(dict(sec=b['sec'],t0=b['start']))
for i,s in enumerate(secs): s['t0']=0 if i==0 else s['t0']-0.6
for i,s in enumerate(secs): s['t1']=secs[i+1]['t0'] if i+1<len(secs) else total
SL={};ST={}
for l in open(f'{E}/slots.txt'):
    a=l.split('#')[0].split()
    if not a: continue
    SL[int(a[0])]=a[1]
    if len(a)>2: ST[int(a[0])]=float(a[2])
N=0;keys={};out={};bud={};err=[];hd=set();inv={}
for s in secs:
    span=s['t1']-s['t0']; n=max(1,round(span/6.5))
    while span/n>8: n+=1
    while n>1 and span/n<5: n-=1
    base=span/n; keys[s['sec']]=[]
    for j in range(n):
        N+=1; k=SL[N]
        if k not in cand or cand[k] not in pr: err.append((N,k,'missing')); continue
        i=cand[k]; a=list(pr[i]); a[3]='60' if i in SLOW else a[3]; w,h,fps,d=int(a[1]),int(a[2]),int(a[3]),float(a[4])
        if i in USED and i not in REAL: err.append((N,k,'used earlier'))
        need=base*(0.8 if fps>=50 else 1)
        if N in ST:                                  # own window: private id so the planner starts exactly here
            i2=f'{i}w{N}'; k2=f'{k}_{N}'; out[k2]=(i2,[i2]+a[1:]); sl[i2]=sl.get(i,''); st=ST[N]; inv[k2]=st
        else: k2=k; out[k2]=(i,a); st=bud.get(i,0.3); bud[i]=st+need+0.1
        if st+need>d-0.2: err.append((N,k,f'too short: needs {st+need:.1f} has {d:.1f}'))
        if not(w>=3840 and h>=2160): hd.add(k2)
        keys[s['sec']].append(k2)
print('ERRORS',err)
open(f'{E}/candidates.txt','w').write(''.join(f'{i} {k}\n' for k,(i,a) in out.items()))
open(f'{E}/probe/probe.tsv','w').write(''.join('\t'.join(a)+'\n' for i,a in out.values()))
open(f'{E}/slugs.tsv','w').write(''.join(f'{i}\t{sl.get(i,"")}\n' for i,a in out.values()))
MUS=json.load(open(f'{E}/mus.json')); CARD=json.load(open(f'{E}/card.json')); SFX=json.load(open(f'{E}/sfxplan.json'))
LBL=dict(l.rstrip('\n').split('\t') for l in open(f'{E}/labels.tsv') if '\t' in l)
notes={}
for k in out:
    b=k.split('_')[0]; c=re.match(r'[A-Za-z]*',b)[0]
    v=LBL.get(b) or LBL.get(c+'*' if c else '#')
    if v and v!='-': notes[k]=v
S=[s['sec'] for s in secs]
P=dict(name='AMAZON_EP020_STRANGEST_FISH',sections={s:dict(keys=keys[s],card=CARD.get(s),music=MUS[s],amb=[['river',0.8]],sfx=SFX.get(s,[])) for s in S},
  fallback=[list(out)[0]],chapters=[S[:4],S[4:7],S[7:10],S[10:]],stand_in=[],pad=0.1,starts=inv,hd_ok=sorted(hd),notes=notes)
json.dump(P,open(f'{E}/plan.json','w'),indent=1)
nh=sum(k in hd for v in keys.values() for k in v); print('total',round(total,1),'shots',N,'HD',nh)
