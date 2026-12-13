# plan13.py EP NAME : chapter EDLs for a section-based script (P lines "Pnnn|SEC|text", SEC = INTRO, S01..S30, OUTRO).
# Inputs: EP/timeline.json, EP/probe/probe.tsv (+ EP/probe/commons.tsv rows in the same 6-column form),
#   EP/pool.json   {"S01":[clip ids, best first], ..., "GEN":[...]}  only visually checked 4K landscape clips
#   EP/cards.json  {"S01":["#1  SKYLODGE ADVENTURE SUITES","Sacred Valley, Peru · ~400 m up"], ...}
#   EP/notes.json  {clipid:"Similar cliff, not the real site"}   on-screen label for stand-in footage
#   EP/chapters.json [["INTRO","S01"],["S02","S03"],...]
# Shots 5-7.5 s, each a fresh window of a clip; prefers least-used clips; falls back to GEN.
import json,sys,collections,random
E,NAME=sys.argv[1],sys.argv[2]; random.seed(13)
T=json.load(open(f'{E}/timeline.json')); total=T['total']
P={}
for fn in ('probe.tsv','commons.tsv'):
    try: rows=open(f'{E}/probe/{fn}')
    except FileNotFoundError: continue
    for l in rows:
        x=l.rstrip('\n').split('\t')
        if len(x)<6: continue
        i,w,h,f,d,u=x[:6]
        try:
            if int(w)>=3840 and int(h)>=2160 and int(w)>int(h) and float(d or 0)>=5.5: P[i]=(int(float(f)),float(d),u)
        except ValueError: pass
POOL={k:[c for c in v if c in P] for k,v in json.load(open(f'{E}/pool.json')).items()}
CARDS=json.load(open(f'{E}/cards.json')); NOTES=json.load(open(f'{E}/notes.json'))
CH=json.load(open(f'{E}/chapters.json')); sec2ch={s:k+1 for k,g in enumerate(CH) for s in g}
beats=[b for b in T['beats'] if b['id']!='BREATH']
USED=collections.defaultdict(list); SECUSE=collections.Counter()
def window(c,dd):
    fps,cd,u=P[c]; opts=[x*0.5 for x in range(int(max(0,cd-dd-0.3)/0.5)+1)]
    for st in opts:
        if all(st+dd<=a or st>=b for a,b in USED[c]): return st
    return None
shots=[]; warn=[]; lastc=None
for k,b in enumerate(beats):
    a=0 if k==0 else b['start']-0.3
    e=total if k==len(beats)-1 else beats[k+1]['start']-0.3
    L=e-a; n=max(1,round(L/6.3)); dd=L/n; sec=b['sec']
    for j in range(n):
        got=None
        for tg,cap in ((sec,3),('GEN',2),(sec,5),('GEN',3)):
            cands=sorted([c for c in POOL.get(tg,[]) if c!=lastc and SECUSE[(sec,c)]<cap],key=lambda c:(SECUSE[(sec,c)],len(USED[c]),POOL[tg].index(c)))
            for c in cands:
                st=window(c,dd)
                if st is not None: got=(c,st,tg); break
            if got: break
        if not got:
            c=min([c for c in POOL.get(sec,[])+POOL['GEN'] if P[c][1]>dd+0.3 and c!=lastc],key=lambda c:(SECUSE[(sec,c)],len(USED[c])))
            got=(c,round(random.uniform(0,P[c][1]-dd-0.3),1),'REUSE'); warn.append(f"reuse {b['id']} {c}")
        c,st,tg=got; USED[c].append((st,st+dd)); SECUSE[(sec,c)]+=1; fps,cd,u=P[c]; lastc=c
        sh={'id':c,'url':u,'start':st,'dur':round(dd,3),'move':'none','beat':b['id'],'fps':fps,'tag':tg,'sec':sec,'ch':sec2ch[sec]}
        if c in NOTES: sh['note']=NOTES[c]
        shots.append(sh)
seen=set()
for s in shots:
    if s['sec'] not in seen:
        seen.add(s['sec'])
        if s['sec'] in CARDS: t,sub=CARDS[s['sec']]; s['text']=[{'t':t,'sub':sub,'at':0.5}]
shots[0]['fade_in']=1.0; shots[-1]['fade_out']=2.5
t=0
for s in shots: s['t0']=round(t,3); t+=s['dur']
json.dump({'shots':shots,'total':total},open(f'{E}/edl_all.json','w'),indent=0)
# chapter files: audio slice a0..a1 = chapter's shot span
for ch in range(1,len(CH)+1):
    ss=[s for s in shots if s['ch']==ch]; a0=ss[0]['t0']; a1=ss[-1]['t0']+ss[-1]['dur']
    json.dump({'name':f'{NAME}_ch{ch}','a0':round(a0,3),'a1':round(a1,3),'audio':f'audio_ch{ch}.m4a','shots':ss},open(f'{E}/edl_ch{ch}.json','w'),indent=0)
print(len(shots),'shots',round(t,1),'of',total,'unique clips',len(set(s['id'] for s in shots)),'stand-in shots',sum('note' in s for s in shots))
print('\n'.join(warn[:60]))
