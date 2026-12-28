# amz_src.py EP : EP/src.txt lines "SEC|card / sub|clip ids|text" + /tmp/a/pool.json -> script.txt, plan_table.txt, candidates.txt, probe/probe.tsv, plan_misc.json
import json,sys,os
E=sys.argv[1]; G=json.load(open('/tmp/a/pool.json')); S=[];T=[];U=[]; os.makedirs(f'{E}/probe',exist_ok=True)
for n,l in enumerate((x for x in open(f'{E}/src.txt') if x.strip()),1):
    a,c,k,t=l.rstrip('\n').split('|',3); p=f'P{n:03d}'
    S.append(f'{p}|P1 {a}|{t}'); T.append(f'{p} | {c} | {k}'); U+=k.split()
M=json.load(open(f'{E}/misc.json')); U+=M['fallback']['P1'].split(); U=list(dict.fromkeys(U)); bad=[u for u in U if u not in G]; print('NOT IN POOL',bad); U=[u for u in U if u in G]
open(f'{E}/script.txt','w').write('\n'.join(S)+'\n'); open(f'{E}/plan_table.txt','w').write('\n'.join(T)+'\n')
open(f'{E}/candidates.txt','w').write(''.join(f'{u} {u}\n' for u in U))
open(f'{E}/probe/probe.tsv','w').write(''.join('\t'.join(map(str,[u,G[u]['w'],G[u]['h'],G[u]['fps'],G[u]['dur'],G[u]['url']]))+'\n' for u in U))
B={}
for l in open('tools/amz_notes.txt'):
    if l.strip(): t,k=l.strip().split('|'); B[t]=k
M['notes']=[[k,t] for t,k in B.items()]; 
# STARTS: begin a clip after the last window an earlier video (amvK, K<this) used
import glob
st={}
for f in sorted(glob.glob('amv[0-9]/edl_ch1.json')):
    if f[:4]>=E: continue
    for s in json.load(open(f))['shots']:
        e=round(s['start']+s['dur']*s['speed']+0.5,2)
        st[s['key']]=max(st.get(s['key'],0),e)
M['start']={k:v for k,v in st.items() if k in U and v+4.8<G[k]['dur']}; full=[k for k in U if k in st and k not in M['start']]; M['start'].update({k:999 for k in full}); print('USED UP in earlier videos:',full)
json.dump(M,open(f'{E}/plan_misc.json','w'),indent=1)
print(len(S),'lines',sum(len(s.split('|')[2].split()) for s in S),'words','HD:',[u for u in U if not G[u]['k4']])
