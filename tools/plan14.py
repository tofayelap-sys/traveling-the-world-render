# plan14.py EP NAME : per-scene footage plan with NO repeated footage (every shot is a fresh, non-overlapping window).
# Inputs: EP/timeline.json, EP/beat_tags.tsv (Pnnn SEC tag1,tag2,...), EP/cand_tagged.tsv (id tag slug),
#   EP/probe/probe.tsv (+commons.tsv rows "Cnnn title w h dur lic ..." with tags from review.tsv),
#   EP/review.tsv (id x|tag|note value), EP/cards.json {SEC:[title,sub]}
import json,sys,collections
E,NAME=sys.argv[1],sys.argv[2]
T=json.load(open(f'{E}/timeline.json')); total=T['total']
TAG={}; 
for l in open(f'{E}/cand_tagged.tsv'):
    x=l.rstrip('\n').split('\t'); TAG[x[0]]=x[1]
EX=set(); NOTE={}
for l in open(f'{E}/review.tsv'):
    if l.startswith('#') or not l.strip(): continue
    i,a,v=l.rstrip('\n').split('\t')[:3]
    if a=='x': EX.add(i)
    elif a=='tag': TAG[i]=v
    elif a=='note': NOTE[i]=v
P={}
for l in open(f'{E}/probe/probe.tsv'):
    x=l.rstrip('\n').split('\t')
    try:
        i,w,h,f,d,u=x[:6]
        if int(w)>=3840 and int(h)>=2160 and int(w)>int(h) and float(d)>=5.5 and i not in EX and i in TAG: P[i]=(int(float(f)),float(d),u)
    except (ValueError,IndexError): pass
try:
    for l in open(f'{E}/probe/commons.tsv'):
        x=l.rstrip('\n').split('\t'); i=x[0]
        if i in TAG and i not in EX: P[i]=(25,float(x[4]),x[7])
except FileNotFoundError: pass
POOL=collections.defaultdict(list)
for i in P: POOL[TAG[i]].append(i)
BT={l.split('\t')[0]:l.rstrip('\n').split('\t')[2].split(',') for l in open(f'{E}/beat_tags.tsv')}
SCENIC=['istanbul','cappadocia','coast','antalya','blacksea','village','kas','mountains','night','sea']
SECFB={'CH05':['hagia','cistern','mosaic','galata','roman','rumeli','sea','night','mosque','edirne'],'CH05B':['konya','bursa','mardin','mosque','edirne','horses','village','mountains'],
'CH06':['rumeli','battle','sea','hagia','galata','night','mosque','topkapi','dolmabahce','edirne','flag'],'CH07':['mosque','topkapi','edirne','dolmabahce','night','sea'],'CH07B':['topkapi','dolmabahce','mosque','night'],'CH12':['rescue','village','mountains','flag','ankara','night']}
CARDS=json.load(open(f'{E}/cards.json'))
secs=[]; [secs.append(b['sec']) for b in T['beats'] if b['id']!='BREATH' and b['sec'] not in secs]
sec2ch={s:k+1 for k,s in enumerate(secs)}
beats=[b for b in T['beats'] if b['id']!='BREATH']
USED=collections.defaultdict(list); LAST={}
def SP(c): f=P[c][0]; return 0.6 if f>=48 else (0.85 if f>=29 else 1.0)
def window(c,dd):
    fps,cd,u=P[c]; st=4.0 if c.startswith('C') else 0.3; dd=dd*SP(c)
    while st+dd<=cd-0.2:
        ok=True
        for a,b in USED[c]:
            if not (st+dd<=a or st>=b): ok=False; st=b+0.1; break
        if ok: return round(st,2)
    return None
PRIO=['CH09','CH10','OPEN','CH13','CH08','CH07B','CH07','CH06','CH05','CH04','CH12','CH11','CH05B','CH03','CH02','CH01']
slots=[]
for n_b,b in enumerate(beats):
    a=0 if n_b==0 else b['start']-0.3
    e=total if n_b==len(beats)-1 else beats[n_b+1]['start']-0.3
    L=e-a; n=max(1,round(L/6.6)); dd=L/n
    for j in range(n): slots.append((b,dd))
POS=collections.defaultdict(list); res={}; warn=[]
order=sorted(range(len(slots)),key=lambda i:(PRIO.index(slots[i][0]['sec']) if slots[i][0]['sec'] in PRIO else 99,i))
for k in order:
    b,dd=slots[k]; tags=BT[b['id']]; got=None
    for gap in (25,12,4,1):
        fb=[t for t in SECFB.get(b['sec'],[]) if t not in tags]
        for tg in tags+fb+[t for t in SCENIC if t not in tags+fb]:
            cands=sorted([c for c in POOL.get(tg,[]) if all(abs(k-q)>=gap for q in POS[c])],key=lambda c:(len(USED[c]),-P[c][1]))
            for c in cands:
                st=window(c,dd)
                if st is not None: got=(c,st,tg); break
            if got: break
        if got: break
    if not got: warn.append(f"NO FOOTAGE {b['id']}"); continue
    c,st,tg=got; USED[c].append((st,st+dd*SP(c))); POS[c].append(k); fps,cd,u=P[c]
    sh={'id':c,'url':u,'start':st,'dur':round(dd,3),'move':'none','beat':b['id'],'fps':fps,'speed':SP(c),'tag':tg,'sec':b['sec'],'ch':sec2ch[b['sec']]}
    if c in NOTE: sh['note']=NOTE[c]
    if tg not in tags: warn.append(f"off-tag {b['id']} {tags[0]} -> {tg}")
    res[k]=sh
shots=[res[k] for k in sorted(res)]
seen=set()
for s in shots:
    if s['sec'] not in seen:
        seen.add(s['sec'])
        if s['sec'] in CARDS: t,sub=CARDS[s['sec']]; s['text']=[{'t':t,'sub':sub,'at':0.6}]
shots[0]['fade_in']=1.0; shots[-1]['fade_out']=3.0
t=0
for s in shots: s['t0']=round(t,3); t+=s['dur']
json.dump({'shots':shots,'total':total},open(f'{E}/edl_all.json','w'),indent=0)
for ch in range(1,len(secs)+1):
    ss=[s for s in shots if s['ch']==ch]; a0=ss[0]['t0']; a1=ss[-1]['t0']+ss[-1]['dur']
    json.dump({'name':f'{NAME}_ch{ch}','a0':round(a0,3),'a1':round(a1,3),'audio':f'audio_ch{ch}.m4a','shots':ss},open(f'{E}/edl_ch{ch}.json','w'),indent=0)
# overlap self-check: no two shots share any frame of the same clip
bad=0
for c,ws in USED.items():
    ws=sorted(ws)
    for (a1,b1),(a2,b2) in zip(ws,ws[1:]):
        if a2<b1: bad+=1
print(len(shots),'shots',round(t,1),'of',total,'clips',len(set(s['id'] for s in shots)),'stand-in',sum('note' in s for s in shots),'overlaps',bad)
print(collections.Counter(w.split()[0] for w in warn)); print('\n'.join(warn[:40]))
