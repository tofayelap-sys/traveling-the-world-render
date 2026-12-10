# plan12.py EP : builds chapter EDLs from timeline.json + script.txt tags + pool.json
# pool.json: {"tag": ["clipid", ...]} (only verified 4K landscape clips, visually checked)
# Each paragraph is covered by shots of 4.5-7.5 s using clips from its tags (round-robin),
# each shot a fresh window of a clip; prefers least-used clips. Writes edl_chN.json and amb/music cues.
import json,sys,collections,random
E=sys.argv[1]; random.seed(7)
T=json.load(open(f'{E}/timeline.json')); total=T['total']
P={}
for l in open(f'{E}/probe/probe.tsv'):
    i,w,h,f,d,u=l.rstrip('\n').split('\t')
    if int(w)>=3840 and int(h)>=2160 and int(w)>int(h) and float(d or 0)>=4.5: P[i]=(int(f),float(d),u)
POOL={k:[c for c in v if c in P] for k,v in json.load(open(f'{E}/pool.json')).items()}
tags={}; chap={}; cards={}
cur=0
for l in open(f'{E}/script.txt'):
    l=l.rstrip('\n')
    if l.startswith('#CH'):
        cur=int(l[3:l.index('|')]); parts=l.split('|'); cards[cur]=(parts[1],parts[2] if len(parts)>2 else '')
    elif l.startswith('P'):
        pid,meta,_=l.split('|',2); ch,tg=meta.split(' ',1); tags[pid]=tg.split(','); chap[pid]=int(ch)
beats=[b for b in T['beats'] if b['id']!='BREATH']
USED=collections.defaultdict(list)  # clip -> [(s,e)]
def pick_window(c,dd):
    fps,cd,u=P[c]
    for st in [x*0.5 for x in range(int(max(0,cd-dd-0.3)/0.5)+1)]:
        if all(st+dd<=a or st>=b for a,b in USED[c]): return st
    return None
shots=[]; warn=[]
for k,b in enumerate(beats):
    a=0 if k==0 else b['start']-0.3
    e=total if k==len(beats)-1 else beats[k+1]['start']-0.3
    L=e-a; n=max(1,round(L/6.2)); dd=L/n
    tl=tags[b['id']]; ti=0
    for j in range(n):
        done=False
        for tries in range(len(tl)):
            tg=tl[(ti+tries)%len(tl)]
            cands=sorted(POOL.get(tg,[]),key=lambda c:(len(USED[c]),random.random()))
            for c in cands:
                st=pick_window(c,dd)
                if st is not None:
                    USED[c].append((st,st+dd)); fps,cd,u=P[c]
                    sh={'id':c,'url':u,'start':st,'dur':round(dd,3),'move':'none','beat':b['id'],'fps':fps,'tag':tg,'ch':chap[b['id']]}
                    shots.append(sh); done=True; break
            if done: ti=(ti+tries+1)%len(tl); break
        if not done:
            warn.append(f"REUSE {b['id']} {tl}")
            c=min([c for tg in tl for c in POOL.get(tg,[]) if P[c][1]>dd+0.3],key=lambda c:len(USED[c]))
            fps,cd,u=P[c]; st=round(random.uniform(0,cd-dd-0.3),2); USED[c].append((st,st+dd))
            shots.append({'id':c,'url':u,'start':st,'dur':round(dd,3),'move':'none','beat':b['id'],'fps':fps,'tag':tl[0],'ch':chap[b['id']]})
# chapter title cards on first shot of each chapter
seen=set()
for s in shots:
    if s['ch'] not in seen:
        seen.add(s['ch']); t,sub=cards[s['ch']]
        if s['ch']>1: s['text']=[{'t':t,'sub':sub,'at':0.6}]
shots[0]['fade_in']=1.0; shots[-1]['fade_out']=2.5
t=0
for s in shots: s['t0']=round(t,3); t+=s['dur']
print(len(shots),'shots',round(t,1),'of',total, 'unique clips',len(set(s['id'] for s in shots)))
print('\n'.join(warn[:40]))
json.dump({'shots':shots,'total':total},open(f'{E}/edl_all.json','w'),indent=0)
