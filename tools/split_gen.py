# split_gen.py CFG.py : cut a finished paragraph-planned film (SRC) into self-contained videos (DST, chapter Pn = video n).
# CFG: SRC, DST, N{id:(text,card|None=keep,keys|None=keep)}, EP[[(LABEL or None,[ids]),...],...], X{'1LABEL':'spare keys'}, FB{'P1':'keys'}, H{n:(hook music,end music)}, M{LABEL:music}, SFX[lines], IPA{}
import json,re,os,shutil,sys
G={}; exec(open(sys.argv[1]).read(),G); S,D=G['SRC'],G['DST']; N=G['N']
O={};SEC={}
for l in open(f'{S}/script.txt'):
    if l[0]=='P': a,s,t=l.rstrip('\n').split('|',2); O[a]=t; SEC[a]=s.split(' ',1)[1]
TB={}
for l in open(f'{S}/plan_table.txt'):
    if l[0]=='P': a,c,k=[x.strip() for x in l.split('|')]; TB[a]=(c,k.split())
X={k:v.split() for k,v in G['X'].items()}; out=[]; rows=[]; cks=[]
for n,e in enumerate(G['EP'],1):
    cks.append([])
    for lab,ids in e:
        for p in ids:
            s=lab or SEC[p]; tx=N[p][0] if p in N else O[p]; c,k=TB.get(p,('',[]))
            if p in N and N[p][1] is not None: c=N[p][1]
            if p in N and N[p][2] is not None: k=N[p][2].split()
            if s=='HOOK': c=''
            want=int((len(tx.split())*.385+1.25)/5.4+.95); pool=X.get(f'{n}{s}',[]); k=list(dict.fromkeys(k))
            while len(k)<want and pool: k.append(pool.pop(0))
            out.append((p,f'P{n} {s}',tx)); rows.append(f"{p}|{c}|{' '.join(k)}"); cks[-1].append(p)
ids=[x[0] for x in out]; assert len(ids)==len(set(ids))
os.makedirs(f'{D}/tts',exist_ok=True); os.makedirs(f'{D}/probe',exist_ok=True)
open(f'{D}/script.txt','w').write(''.join('|'.join(x)+'\n' for x in out)); open(f'{D}/plan_table.txt','w').write('\n'.join(rows)+'\n')
J=f'{D}/tts/text.json'; T=json.load(open(J)) if os.path.exists(J) else {}; T0=json.load(open(f'{S}/tts/text.json'))
for p,s,t in out:
    if p in O and t==O[p] and T.get(p)!=t: assert T0.get(p,t)==t,p; shutil.copy(f'{S}/tts/{p}.wav',f'{D}/tts/{p}.wav'); T[p]=t
json.dump(T,open(J,'w'),ensure_ascii=False)
P=json.load(open(f'{S}/plan_misc.json')); FB=dict(G['FB'])
json.dump(dict(name=P['name'],gap=1.25,max_reuse=1,fade_in=.5,fallback=FB,notes=P.get('notes',[]),start=P.get('start',{}),cy=P.get('cy',{}),n={},after={c[-1]:7 for c in cks[:-1]},part_end=[c[-1] for c in cks],part_start=[c[0] for c in cks]),open(f'{D}/plan_misc.json','w'),indent=1,ensure_ascii=False)
for f in ('candidates.txt','slugs.tsv','mix.json'): shutil.copy(f'{S}/{f}',f'{D}/{f}')
shutil.copy(f'{S}/probe/probe.tsv',f'{D}/probe/probe.tsv')
open(f'{D}/ipa.tsv','w').write(open(f'{S}/ipa.tsv').read().rstrip('\n')+'\n'+''.join(f'{a}\t{b}\n' for a,b in G.get('IPA',{}).items()))
if not os.path.exists(f'{D}/amb'): os.symlink(f'../{S}/amb',f'{D}/amb')
M={}
for l in open(f'{S}/sb_map.txt'):
    if '|' in l: a,t,o=[x.strip() for x in l.split('|')]; M[a.split(' ',1)[1]]=f'{t}|{o}'
M.update(G['M']); sec=[]; [sec.append(x[1]) for x in out if x[1] not in sec]; m=[]
for s in sec:
    n,k=int(s[1]),s.split(' ',1)[1]; v=G['H'][n][0] if k=='HOOK' else G['H'][n][1] if k=='END' else M.get(k)
    if v and not (m and m[-1].split('|')[1]==v.split('|')[0]): m.append(f'{s}|{v}')
open(f'{D}/sb_map.txt','w').write('\n'.join(m)+'\n')
ol=[l.rstrip('\n') for l in open(f'{S}/sfx_table.txt') if l.split('|')[0] in ids]+G['SFX']
open(f'{D}/sfx_table.txt','w').write('\n'.join(ol)+'\n')
w=[0]*(len(cks)+1)
for p,s,t in out: w[int(s[1])]+=len(t.split())*.37/60+.02
print(len(out),'lines; est min',[round(x,1) for x in w[1:]],'keys missing:',[k for r in rows for k in r.split('|')[2].split() if k not in {l.split()[1] for l in open(f'{S}/candidates.txt') if len(l.split())>1}])
