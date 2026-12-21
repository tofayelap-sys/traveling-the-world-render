# build_plan9.py : merge amz009 + amz009b probes, map script beats -> shot keys by category, write amz009/plan.json (consumed by tools/plan_amz.py)
import json,os,re,soundfile as sf
E='amz010'
def rows(p):
    if not os.path.exists(p): return []
    return [l.rstrip('\n').split('\t') for l in open(p) if l.strip()]
pr={}
import glob
for p in sorted(glob.glob('amz00[1-9]*/probe/probe*.tsv'))+['amz010/probe/probe_main.tsv','amz010r/probe/probe.tsv','amz010b/probe/probe.tsv','amz010x/probe/probe.tsv']:
    for a in rows(p):
        if len(a)>=6 and not a[0].isdigit() and not a[0].startswith('px'):
            m=re.search(r'/video-files/(\d+)/',a[5]); 
            if m: a[0]=m[1]
        if len(a)>=6 and (a[0].isdigit() or a[0].startswith('px')) and a[1].isdigit() and int(a[1])>0 and a[5].startswith('http'):
            if a[0] not in pr or int(a[1])>int(pr[a[0]][1]): pr[a[0]]=a
open(f'{E}/probe/probe_merged.tsv','w').write(''.join('\t'.join(a)+'\n' for a in pr.values()))
cand={}
for p in [f'{E}/candidates.txt']:
    for l in open(p):
        a=l.split()
        if len(a)>=2 and a[1] not in cand and a[0] not in cand.values(): cand[a[1]]=a[0]

REJIDS=set(open(f'{E}/reject_ids.txt').read().split()); REJECT={k for k,i in cand.items() if i in REJIDS}
HD_CATS=('frg','spi','cen','kf','owl','bat','ott','mky','wcat','her','web','man','stk','liz','ngt','riv','prey','x','bfrg','bott','bbat','brod','bmon','bisl','bdam','bsed')
USED=set(open(f'{E}/used_edl_ids.txt').read().split())
def ok(k):
    i=cand.get(k); a=pr.get(i)
    if not a or i in USED or k in REJECT: return False
    w,h,d=int(a[1]),int(a[2]),float(a[4] or 0)
    if w<h: return False
    if w>=3840 and h>=2160 and d>=5.5: return True
    return k.startswith(HD_CATS) and w>=1920 and d>=5.5
HD_OK=[k for k in cand if ok(k) and int(pr[cand[k]][1])<3840]
def cat(k): return re.match(r'[a-z]+',k)[0]
bycat={}
for k in cand:
    if ok(k): bycat.setdefault(cat(k),[]).append(k)
# 4K first inside each category
for c in bycat: bycat[c].sort(key=lambda k:(int(pr[cand[k]][1])<3840))
BK={}
for l in open(f'{E}/beats_cats.txt'):
    a=l.split(); BK[a[0]]=[k for c in a[1:] for k in bycat.get(c,[])]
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
P_FALL=[k for k in bycat.get('prf',[])+bycat.get('priv',[])+bycat.get('riv',[])]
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
        # prefer clips not yet used at all, then partially used
        usedid={cand[x] for x in budget}
        fresh=[k for k in lst if cand[k] not in usedid]; old=[k for k in lst if cand[k] in usedid]
        order=fresh+old
        if ks and order and order[0]==ks[-1]: order=order[1:]+order[:1]
        PF=[x for x in P_FALL if cand[x] not in usedid]
        k=next((x for x in fresh+PF if fits(x)),None) or next((x for x in order+P_FALL if fits(x)),None)
        if k is None: raise SystemExit(f'no clip left for {b["id"]}')
        use(k); ks.append(k); report.append((s['sec'],j,round(a0,1),b['id'],k))
    keys_by_sec[s['sec']]=ks
json.dump(report,open(f'{E}/beat_map.json','w'))
SECS=[s['sec'] for s in secs]
MUS={'COLD OPEN':'dvorak9_i','RULE 1 BECOME INVISIBLE':'dvorak9_iii','RULE 2 PATIENCE WINS':'pastoral1','RULE 3 CARRY A WEAPON':'dvorak9_i',
 'RULE 4 SET A TRAP':'dvorak9_iii','RULE 5 OWN THE NIGHT':'dvorak9_ii','RULE 6 HUNT AS A FAMILY':'pastoral1','RULE 7 LIE TO YOUR PREY':'dvorak9_iii',
 'THE TWIST':'dvorak9_i','THE ENDING':'dvorak9_ii'}
CARD={'RULE 1 BECOME INVISIBLE':['RULE 1 · BECOME INVISIBLE','Ambush and camouflage'],'RULE 2 PATIENCE WINS':['RULE 2 · PATIENCE WINS','Wait, then strike'],
 'RULE 3 CARRY A WEAPON':['RULE 3 · CARRY A WEAPON','Venom'],'RULE 4 SET A TRAP':['RULE 4 · SET A TRAP','Silk'],'RULE 5 OWN THE NIGHT':['RULE 5 · OWN THE NIGHT','Silent wings, sonar'],
 'RULE 6 HUNT AS A FAMILY':['RULE 6 · HUNT AS A FAMILY','Giant otters'],'RULE 7 LIE TO YOUR PREY':['RULE 7 · LIE TO YOUR PREY','The margay'],'THE TWIST':['THE TWIST','Lake Guri, Venezuela']}
SFX={'COLD OPEN':[['impact',0.4,0.35]],'THE TWIST':[['impact',0.3,0.3]]}
LBL={'frg':'Illustrative: other frog species, not the horned frog','pfrg':'Illustrative: other frog species','man':'Illustrative: mantis species outside the Amazon',
 'spi':'Illustrative: other spider species, not Phoneutria','pspi':'Illustrative: other spider species','web':'Illustrative: orb weaver species outside the Amazon',
 'cen':'Illustrative: other centipede species','pcen':'Illustrative: other centipede species','her':'Illustrative: other heron/egret species','pher':'Illustrative: other heron/egret species',
 'kf':'Illustrative: other kingfisher species','owl':'Illustrative: other owl species','bat':'Illustrative: fruit bats, not the bulldog bat',
 'ott':'Illustrative: smaller otter species, not the giant otter','pott':'Illustrative: smaller otter species','mky':'Illustrative: marmosets/tamarins, not pied tamarins','pmky':'Illustrative: other monkey species',
 'wcat':'Illustrative: other small wild cats, not the margay','liz':'Illustrative footage','pliz':'Illustrative footage','stk':'Illustrative footage','pstk':'Illustrative footage',
 'xfrg':'Illustrative: a related horned frog species','bfrg':'Illustrative: other frog species','xcen':'Illustrative: other centipede species','xowl':'Illustrative: owl species outside the Amazon','xkf':'Illustrative: other kingfisher species',
 'bbat':'Illustrative: other bat species, not the bulldog bat','xbat':'Illustrative: other bat species, not the bulldog bat','xott':'Illustrative: smaller otter species, not the giant otter','bott':'Illustrative: smaller otter species, not the giant otter',
 'bdam':'Illustrative: a hydroelectric dam, not Guri','bisl':'Illustrative: forested lake islands, not Lake Guri','brod':'Illustrative: rodents (agouti/capybara)','bmon':'Illustrative footage','bsed':'Illustrative footage',
 'prey':'Illustrative footage','pprey':'Illustrative footage','prap':'Illustrative footage','pfsh':'Illustrative footage'}
stand=[k for k in cand if cat(k) in LBL]
notes={k:LBL[cat(k)] for k in stand}
notes['xott4']='Giant otters (filmed in a zoo)'; notes['xfrg1']='Illustrative: a related horned frog species (captive)'
ch=[SECS[:3],SECS[3:5],SECS[5:8],SECS[8:]]
P=dict(name='AMAZON_EP010_HOW_PREDATORS_SURVIVE',sections={s:dict(keys=keys_by_sec[s],card=CARD.get(s),music=MUS[s],amb=[['forest_day',0.9]],sfx=SFX.get(s,[])) for s in SECS},
       fallback=P_FALL[:10],chapters=ch,stand_in=stand,hd_ok=HD_OK,notes=notes)
json.dump(P,open(f'{E}/plan.json','w'),indent=1)
print('cats',{c:len(v) for c,v in bycat.items()})
print('beats with no usable key:',[b for b,v in BK.items() if not v])
print('total',round(total,1),'shots',len(report),'hd shots',sum(1 for r in report if r[4] in HD_OK))
