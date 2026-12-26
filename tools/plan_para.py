# plan_para.py EP : like plan_amz.py, but the shots are planned per paragraph, so each picture sits under its own sentence.
# EP/plan_table.txt lines: "P001 | card title / sub (optional) | keys in the order spoken"; EP/plan_misc.json: name, fallback{chapter:keys}, notes, cy, start, max_reuse, hd ok automatically.
# (from plan_amz.py) Reads EP/script.txt (P lines), EP/tts/*.wav, EP/probe/probe.tsv,
# EP/candidates.txt ("id key"), EP/plan.json {sections:{SEC:{keys:[...],card:[t,sub],music:slug,amb:[[name,vol],...],sfx:[[name,offset,vol],...]}},
# fallback:[keys], stand_in:[keys], name, chapters:[[SEC,...],...]}
# Writes timeline.json, edl_chN.json, edl_all.json, music_cues.json, amb_cues.json. Shots 5-8 s, no clip window reused.
import json,sys,os,re,soundfile as sf
E=sys.argv[1]; P=json.load(open(f'{E}/plan_misc.json')); TB={}
for l in open(f'{E}/plan_table.txt'):
    if not l.strip() or l[0]=='#': continue
    a,c,k=[x.strip() for x in l.split('|')]; TB[a]=dict(card=[x.strip() for x in c.partition(' / ')[::2]] if c else None,keys=k.split())
NOTE={k:t for g,t in P.get('notes',[]) for k in g.split()}
key2id={}
for l in open(f'{E}/candidates.txt'):
    a=l.split()
    if len(a)>=2 and a[0][0]!='#': key2id[a[1]]=a[0]
for a,d in TB.items():
    for k in d['keys']:
        if k not in key2id: print('UNKNOWN',a,k)
probe={}
for l in open(f'{E}/probe/probe.tsv'):
    a=l.rstrip('\n').split('\t')
    if len(a)>=6 and int(a[1])>=1920 and int(a[2])>=1080 and a[5].startswith('http') and float(a[4] or 0)>=4.8: probe[a[0]]=dict(w=int(a[1]),fps=int(a[3]) or 25,dur=float(a[4]),url=a[5])
LEAD,GAP,SECGAP,TAIL=2.5,P.get('gap',0.75),P.get('secgap',1.7),7.0
beats=[];t=LEAD;prev=None
for l in open(f'{E}/script.txt'):
    if not l.startswith('P'): continue
    pid,sec,_=l.rstrip('\n').split('|',2)
    if prev and sec!=prev: t+=SECGAP-GAP
    d=sf.info(f'{E}/tts/{pid}.wav').duration
    beats.append(dict(id=pid,sec=sec,start=round(t,3),dur=round(d,3))); t+=d+GAP+P.get('after',{}).get(pid,0); prev=sec
total=round(t-GAP+TAIL,3)
secs=[];
for b in beats:
    if not secs or secs[-1]['sec']!=b['sec']: secs.append(dict(sec=b['sec'],t0=b['start']))
for i,s in enumerate(secs): s['t0']=0 if i==0 else round(s['t0']-0.6,3); 
for i,s in enumerate(secs): s['t1']=secs[i+1]['t0'] if i+1<len(secs) else total
json.dump(dict(total=total,beats=beats,sections=secs),open(f'{E}/timeline.json','w'),indent=1)
used={}; reuses={}; shots=[]; miss=[]; MR=P.get('max_reuse',1)
def need(i,d): return d*(0.8 if probe[i]['fps']>=50 else 1.0)
def fresh(pool,d,prev):
    for kk in pool:
        i=key2id.get(kk)
        if not i or i not in probe or i==prev: continue
        st=used.get(i,P.get('start',{}).get(kk,0.3))
        if st+need(i,d)>probe[i]['dur']-0.15: continue
        used[i]=st+need(i,d)+0.5; return kk,i,st
def again(pool,d,prev):
    b=None
    for kk in pool:
        i=key2id.get(kk)
        if not i or i not in probe or i==prev or probe[i]['dur']-0.4<need(i,d) or reuses.get(i,0)>=MR: continue
        if b is None or reuses.get(i,0)<b[0]: b=(reuses.get(i,0),kk,i)
    if b:
        c,kk,i=b; reuses[i]=c+1; return kk,i,round(((0.37+0.61*c)%1)*max(0,probe[i]['dur']-0.3-need(i,d))+0.1,2)
S0={s['t0'] for s in secs}
for bi,b in enumerate(beats):
    t0=[s['t0'] for s in secs if s['sec']==b['sec']][0] if bi==0 or beats[bi-1]['sec']!=b['sec'] else round(b['start']-0.35,3)
    if bi+1==len(beats): t1=total
    elif beats[bi+1]['sec']!=b['sec']: t1=[s['t0'] for s in secs if s['sec']==beats[bi+1]['sec']][0]
    else: t1=round(beats[bi+1]['start']-0.35,3)
    row=TB.get(b['id'],dict(card=None,keys=[])); keys=row['keys']; span=t1-t0
    n=min(max(1,len(keys)),max(1,int(span/4.6)))
    while span/n>7.8: n+=1
    n=P.get('n',{}).get(b['id'],n)
    base=span/n; t=t0; pool=list(keys); FB=P['fallback'].get(b['sec'][:2],'').split()
    for j in range(n):
        d=round(base,3) if j<n-1 else round(t1-t,3); prev=shots[-1]['id'] if shots else None
        g=fresh(pool,d,prev); src='key'
        if not g: g=again(keys,d,prev); src='again'
        if not g: g=fresh(FB,d,prev); src='FB'
        if not g: g=again(FB,d,prev); src='FB2'
        if not g: miss.append((b['id'],j)); print('MISSING',b['id'],j); continue
        k,i,st=g
        if src=='key': pool=pool[pool.index(k)+1:]+pool[:pool.index(k)+1]
        else: print(src,b['id'],k)
        sh=dict(id=i,key=k,url=probe[i]['url'],start=round(st,2),dur=d,move=['none','pan_r','none','pan_l','rise'][len(shots)%5] if probe[i]['w']>=3840 else 'none',
                fps=probe[i]['fps'],speed=0.8 if probe[i]['fps']>=50 else 1.0,sec=b['sec'],pid=b['id'],t0=round(t,3))
        if j==0 and row['card']: sh['text']=[dict(t=row['card'][0],sub=row['card'][1],at=0.5)]
        if k in NOTE: sh['note']=NOTE[k]
        if k in P.get('cy',{}): sh['cy']=P['cy'][k]
        shots.append(sh); t+=d
if shots: shots[0]['fade_in']=P.get('fade_in',1.5); shots[-1]['fade_out']=2.5
for q in P.get('part_end',[]): [x for x in shots if x['pid']==q][-1]['fade_out']=2.5
for q in P.get('part_start',[]): [x for x in shots if x['pid']==q][0]['fade_in']=0.5
# chapters
chs=[[s['sec'] for s in secs if s['sec'].startswith(f'P{i} ')] for i in range(1,10)]; chs=[c for c in chs if c]; out=[]
for ci,names in enumerate(chs,1):
    ss=[x for x in shots if x['sec'] in names]
    a0=min(x['t0'] for x in ss); a1=max(x['t0']+x['dur'] for x in ss)
    out.append(dict(name=f"{P['name']}_ch{ci}",a0=round(a0,3),a1=round(a1,3),audio=f'audio_ch{ci}.m4a',shots=ss))
    json.dump(out[-1],open(f'{E}/edl_ch{ci}.json','w'),indent=0)
json.dump(dict(name=P['name'],shots=shots),open(f'{E}/edl_all.json','w'),indent=0)
from collections import Counter
print('total',total,'shots',len(shots),'missing',miss,'durs',min(x['dur'] for x in shots),max(x['dur'] for x in shots),'distinct',len({x['id'] for x in shots}))
