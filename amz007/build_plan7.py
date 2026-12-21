# build_plan7.py : merge probes, map script beats -> shot keys, write amz007/plan.json (consumed by tools/plan_amz.py)
import json,os,soundfile as sf
E='amz007'
def rows(p):
    if not os.path.exists(p): return []
    return [l.rstrip('\n').split('\t') for l in open(p) if l.strip()]
pr={}
for p in [f'{E}/probe/probe_main.tsv','amz007b/probe/probe.tsv','amz007r/probe/probe.tsv','amz007s/probe/probe.tsv',f'{E}/pool_probe.tsv']:
    for a in rows(p):
        if len(a)>=6 and a[0].isdigit() and a[1].isdigit() and int(a[1])>0 and a[5].startswith('http'):
            if a[0] not in pr or int(a[1])>int(pr[a[0]][1]): pr[a[0]]=a
open(f'{E}/probe/probe.tsv','w').write(''.join('\t'.join(a)+'\n' for a in pr.values()))
cand={}
for p in [f'{E}/candidates_main.txt','amz007b/candidates.txt',f'{E}/pool_cand.txt']:
    for l in open(p):
        a=l.split()
        if len(a)==2 and a[1] not in cand: cand[a[1]]=a[0]
open(f'{E}/candidates.txt','w').write(''.join(f'{i} {k}\n' for k,i in cand.items()))
HD_OK=['cob1','lea4','lea14','med2','med18','snk2','snk4','snk7','snk8','snk9','snk12','snk13','ven1','egg1','egg3','egg4','egg6','med11','med16','med19','med20','amb1','amb3','rod2','rod4','rod5','rod6','rod11','ngt1','ngt2','ngt3','lea2','lea6','lea8','lea9','lea10','wlk1','wlk2','rn1','rn2','plm1','rf2','rf5','rf9','med3','med4','med7','med12','trl2','trl4','def1','def2','def3','fog6','fog7','lea19','lea13','lea15','med14','med15','med6','snx1','liz1']
USED=set(open(f'{E}/used_edl_ids.txt').read().split())
def ok(k):
    i=cand.get(k); a=pr.get(i)
    if not a or i in USED: return False
    w,h,d=int(a[1]),int(a[2]),float(a[4] or 0)
    if w<h or k in ('snk11','snx2','snk10'): return False
    if w>=3840 and h>=2160 and d>=5.5: return True
    return k in HD_OK and w>=1920 and d>=5.5
hd_used=set()
BK={}
for l in open(f'{E}/beats_keys.txt'):
    a=l.split(); BK[a[0]]=[k for k in a[1:] if ok(k)]
# timeline (same constants as plan_amz)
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
P_FALL=[k for k in ['fog1','fog2','plm3','lea11','trn1','rod1','lea1','rn3','priv43','pstr9'] if ok(k)]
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
        def fits(k):
            a=pr[cand[k]]; sp=0.8 if int(a[3])>=50 else 1.0
            return budget.get(k,0.3)+base*sp <= float(a[4])-0.2
        def use(k):
            a=pr[cand[k]]; sp=0.8 if int(a[3])>=50 else 1.0; budget[k]=budget.get(k,0.3)+base*sp+0.5
        p0=ptr.get(b['id'],0); order=[lst[(p0+x)%len(lst)] for x in range(len(lst))]
        if ks and len(order)>1 and order[0]==ks[-1]: order=order[1:]+order[:1]
        nb=[k for bb in sorted(sb,key=lambda bb:abs(bb['start']-b['start'])) for k in BK[bb['id']]]
        k=next((x for x in order+nb+P_FALL if fits(x)),None)
        if k is None: raise SystemExit(f'no clip left for {b["id"]}')
        use(k); ptr[b['id']]=p0+1
        ks.append(k); report.append((s['sec'],j,round(a0,1),b['id'],k))
    keys_by_sec[s['sec']]=ks
json.dump(report,open(f'{E}/beat_map.json','w'))
MUS={'COLD OPEN':'brahms1','THE SILENT FATE':'funebre','HOW BIG IS A BUSHMASTER':'dvorak9a','WHERE BUSHMASTERS LIVE':'eroica','THE ULTIMATE AMBUSH':'brahms1',
     'THE VENOM':'dvorak9a','HOW DANGEROUS IS IT TO PEOPLE':'funebre','BUSHMASTER VS FER-DE-LANCE':'eroica','A MOTHER UNDERGROUND':'eroica','BORN DANGEROUS':'eroica','THE TWIST':'brahms1','ENDING':'dvorak9a'}
CARD={'THE SILENT FATE':['SILENT FATE','Lachesis muta'],'HOW BIG IS A BUSHMASTER':['HOW BIG?','Longest viper in the Americas'],'WHERE BUSHMASTERS LIVE':['WHERE IT LIVES','East of the Andes · Amazon · Trinidad'],
      'THE ULTIMATE AMBUSH':['THE AMBUSH','Waiting in the dark'],'THE VENOM':['THE VENOM','200 to 400+ mg per bite'],'HOW DANGEROUS IS IT TO PEOPLE':['CAN IT KILL YOU?','What the hospital data says'],
      'BUSHMASTER VS FER-DE-LANCE':['BUSHMASTER VS FER-DE-LANCE',''],'A MOTHER UNDERGROUND':['A MOTHER UNDERGROUND','The New World\u2019s only egg-laying pit viper'],
      'BORN DANGEROUS':['BORN DANGEROUS','Fangs and venom from day one'],'THE TWIST':['THE TWIST',''],'ENDING':None,'COLD OPEN':None}
SFX={'COLD OPEN':[['impact',0.4,0.35]],'THE VENOM':[['heartbeat',40,0.5]],'HOW DANGEROUS IS IT TO PEOPLE':[['impact',0.3,0.3]],'THE TWIST':[['impact',0.3,0.3]]}
stand=[k for k in cand if k.startswith(('snk','snx','cob','psn'))]
notes={k:'Illustrative: another snake species, not a bushmaster' for k in stand}
for k in ['snk8','snk9']: notes[k]='Illustrative: a related viper, not a bushmaster'
for k in ['egg1','egg2','egg3','egg4','egg5','egg6']: notes[k]='Illustrative: bird eggs'
notes['ven1']='Illustrative: venom extraction'
for k in ['liz1','liz2','liz3']: notes[k]='Illustrative footage'
P=dict(name='AMAZON_EP007_BUSHMASTER',sections={s['sec']:dict(keys=keys_by_sec[s['sec']],card=CARD.get(s['sec']),music=MUS[s['sec']],amb=[['forest_day',0.9]],sfx=SFX.get(s['sec'],[])) for s in secs},
       fallback=[k for k in ['fog1','fog2','lea18','plm3','lea11','trn1','rod1','lea1','lea5','rn3'] if ok(k)],
       chapters=[['COLD OPEN','THE SILENT FATE','HOW BIG IS A BUSHMASTER'],['WHERE BUSHMASTERS LIVE','THE ULTIMATE AMBUSH'],['THE VENOM','HOW DANGEROUS IS IT TO PEOPLE'],['BUSHMASTER VS FER-DE-LANCE','A MOTHER UNDERGROUND','BORN DANGEROUS','THE TWIST','ENDING']],
       stand_in=stand,hd_ok=HD_OK,notes=notes)
json.dump(P,open(f'{E}/plan.json','w'),indent=1)
empty=[b for b,v in BK.items() if not v]
print('beats with no usable key:',empty)
print('total',round(total,1),'shots',len(report))
