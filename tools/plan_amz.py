# plan_amz.py EP : Amazon-series planner. Reads EP/script.txt (P lines), EP/tts/*.wav, EP/probe/probe.tsv,
# EP/candidates.txt ("id key"), EP/plan.json {sections:{SEC:{keys:[...],card:[t,sub],music:slug,amb:[[name,vol],...],sfx:[[name,offset,vol],...]}},
# fallback:[keys], stand_in:[keys], name, chapters:[[SEC,...],...]}
# Writes timeline.json, edl_chN.json, edl_all.json, music_cues.json, amb_cues.json. Shots 5-8 s, no clip window reused.
import json,sys,os,soundfile as sf
E=sys.argv[1]; P=json.load(open(f'{E}/plan.json'))
key2id={}; 
for l in open(f'{E}/candidates.txt'):
    a=l.split()
    if len(a)>=2: key2id[a[1]]=a[0]
HDOK={key2id[k] for k in P.get('hd_ok',[]) if k in key2id}
probe={}
for l in open(f'{E}/probe/probe.tsv'):
    a=l.rstrip('\n').split('\t')
    if len(a)>=6 and int(a[1])>=3840 and int(a[2])>=2160 and float(a[4] or 0)>=5.5: probe[a[0]]=dict(w=int(a[1]),fps=int(a[3]),dur=float(a[4]),url=a[5])
    elif len(a)>=6 and a[0] in HDOK and int(a[1])>=1920 and a[5].startswith('http'): probe[a[0]]=dict(w=int(a[1]),fps=int(a[3]) or 25,dur=float(a[4] or 0) or 9.0,url=a[5],hd=1)
LEAD,GAP,SECGAP,TAIL=2.5,0.75,1.7,7.0
beats=[];t=LEAD;prev=None
for l in open(f'{E}/script.txt'):
    if not l.startswith('P'): continue
    pid,sec,_=l.rstrip('\n').split('|',2)
    if prev and sec!=prev: t+=SECGAP-GAP
    d=sf.info(f'{E}/tts/{pid}.wav').duration
    beats.append(dict(id=pid,sec=sec,start=round(t,3),dur=round(d,3))); t+=d+GAP; prev=sec
total=round(t-GAP+TAIL,3)
secs=[];
for b in beats:
    if not secs or secs[-1]['sec']!=b['sec']: secs.append(dict(sec=b['sec'],t0=b['start']))
for i,s in enumerate(secs): s['t0']=0 if i==0 else round(s['t0']-0.6,3); 
for i,s in enumerate(secs): s['t1']=secs[i+1]['t0'] if i+1<len(secs) else total
json.dump(dict(total=total,beats=beats,sections=secs),open(f'{E}/timeline.json','w'),indent=1)
used={}  # id -> next free source second
def take(k,d,sp):
    i=key2id.get(k)
    if not i or i not in probe: return None
    s=used.get(i,P.get("start",{}).get(k,0.3)); need=d*sp
    if s+need>probe[i]['dur']-0.2: return None
    used[i]=s+need+0.5; return i,s
RESV=P.get('reserve',{}); RES=set(RESV.values()); reuses={}; shots=[]; standin=set(P.get('stand_in',[])); miss=[]
for s in secs:
    sp_=P['sections'][s['sec']]; keys=sp_['keys']; span=s['t1']-s['t0']
    SL=P.get('shot_len',{}).get(s['sec'],6.5); n=max(1,round(span/SL))
    while span/n>8: n+=1
    while n>1 and span/n<4.5: n-=1
    base=span/n; t=s['t0']; ki=0
    if s['sec'] in RESV: keys=[RESV[s['sec']]]+[x for x in keys if x!=RESV[s['sec']]]
    for j in range(n):
        d=round(base,3) if j<n-1 else round(s['t1']-t,3)
        prev_id=shots[-1]['id'] if shots else None
        def fresh(pool,off,again=False):
            for q in range(len(pool)):
                kk=pool[(off+q)%len(pool)]
                if (key2id.get(kk)==prev_id)!=again: continue
                if kk in RES and RESV.get(s['sec'])!=kk: continue
                pr=probe.get(key2id.get(kk,''),{}); spd=0.8 if pr.get('fps',25)>=50 else 1.0
                g=take(kk,d,spd)
                if g: return kk,g
            return None,None
        def reuse(pool):
            best=None
            for kk in pool:
                ii=key2id.get(kk)
                if not ii or ii not in probe or ii==prev_id or (kk in RES and RESV.get(s['sec'])!=kk): continue
                pr=probe[ii]; need=d*(0.8 if pr.get('fps',25)>=50 else 1.0)
                if pr['dur']-0.5<need: continue
                sc=reuses.get(ii,0)
                if best is None or sc<best[0]: best=(sc,kk,ii,need)
            if not best: return None,None
            _,kk,ii,need=best; c=reuses.get(ii,0)
            if c>=P.get('max_reuse',3): return None,None
            reuses[ii]=c+1
            return kk,(ii,round(((0.37+0.61*c)%1.0)*max(0,probe[ii]['dur']-0.3-need)+0.2,2))
        k,got=fresh(keys,ki)
        if got is None and P.get('again',1): k,got=fresh(keys,ki,True)
        if got is None and P.get('reuse'): k,got=reuse(keys)
        if got is None: k,got=fresh(P['fallback'],ki*7)
        if got is None and P.get('reuse'): k,got=reuse(P['fallback'])
        if got is None: miss.append((s['sec'],j)); k=None
        ki+=1
        if got is None: continue
        i,st=got
        sh=dict(id=i,key=k,url=probe[i]['url'],start=round(st,2),dur=d,move=['none','pan_r','none','pan_l','rise'][len(shots)%5] if probe[i]['w']>=3840 else 'none',
                fps=probe[i]['fps'],speed=0.8 if probe[i]['fps']>=50 else 1.0,sec=s['sec'],t0=round(t,3))
        if j==0 and sp_.get('card'): sh['text']=[dict(t=sp_['card'][0],sub=sp_['card'][1],at=0.5)]
        if k in standin: sh['note']=P.get('stand_in_note','Illustrative footage: related species')
        if sp_.get('illus') and k not in sp_.get('exact',[]): sh['note']=sp_.get('note_text','Illustrative footage')
        if k in P.get('notes',{}): sh['note']=P['notes'][k]
        if k in P.get('cy',{}): sh['cy']=P['cy'][k]
        shots.append(sh); t+=d
if shots: shots[0]['fade_in']=1.5; shots[-1]['fade_out']=2.5
# chapters
chs=P['chapters']; out=[]
for ci,names in enumerate(chs,1):
    ss=[x for x in shots if x['sec'] in names]
    a0=min(x['t0'] for x in ss); a1=max(x['t0']+x['dur'] for x in ss)
    out.append(dict(name=f"{P['name']}_ch{ci}",a0=round(a0,3),a1=round(a1,3),audio=f'audio_ch{ci}.m4a',shots=ss))
    json.dump(out[-1],open(f'{E}/edl_ch{ci}.json','w'),indent=0)
json.dump(dict(name=P['name'],shots=shots),open(f'{E}/edl_all.json','w'),indent=0)
mc=[];ac=[];moff={}
for s in secs:
    c=P['sections'][s['sec']]
    if c.get('music'):
        m=c['music']; o=moff.get(m,0); mc.append([s['t0'],s['t1'],os.path.abspath(f"{E}/music/{m}.ogg"),o]); moff[m]=o+(s['t1']-s['t0'])
    for name,vol in c.get('amb',[]): ac.append([s['t0'],s['t1'],os.path.abspath(f'{E}/amb/{name}.wav'),0,vol])
    for name,off,vol in c.get('sfx',[]): ac.append([s['t0']+off,s['t0']+off+3,os.path.abspath(f'{E}/amb/{name}.wav'),0,vol])
# merge consecutive identical music cues
m2=[]
for c in mc:
    if m2 and m2[-1][2]==c[2] and abs(m2[-1][1]-c[0])<0.01 and abs(m2[-1][3]+(m2[-1][1]-m2[-1][0])-c[3])<0.01: m2[-1][1]=c[1]
    else: m2.append(c)
json.dump(m2,open(f'{E}/music_cues.json','w')); json.dump(ac,open(f'{E}/amb_cues.json','w'))
from collections import Counter
print('total',total,'shots',len(shots),'missing',miss,'durs',min(x['dur'] for x in shots),max(x['dur'] for x in shots),'distinct',len({x['id'] for x in shots}))
