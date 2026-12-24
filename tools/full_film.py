# full_film.py EP OUT full_cfg.json : one continuous film from the chapter files already rendered for EP.
# cfg: {name, tag, order:[[chapter, first section, last section],...], music:[slugs, one per block of sections], block:seconds}
# Writes OUT/{timeline,music_cues,amb_cues,full}.json (audio is mixed in the new order; cuts are frame exact).
import json,sys,os
E,O,C=sys.argv[1],sys.argv[2],json.load(open(sys.argv[3])); os.makedirs(O,exist_ok=True)
T=json.load(open(f'{E}/timeline.json')); amb=json.load(open(f'{E}/amb_cues.json')); S={s['sec']:s for s in T['sections']}
names=[s['sec'] for s in T['sections']]
beats=[];ac=[];segs=[];secs=[];t=0.0
for ch,a,b in C['order']:
    J=json.load(open(f'{E}/edl_ch{ch}.json')); shots=J['shots']; block=names[names.index(a):names.index(b)+1]
    f=0;f0=f1=None
    for x in shots:
        n=round(x['dur']*25)
        if x['sec'] in block:
            if f0 is None: f0=f; n0=x['t0']
            f1=f+n
        f+=n
    d=(f1-f0)/25; o=t-n0; segs.append(dict(ch=ch,file=J['name']+'.mp4',f0=f0,f1=f1,t=round(t,3)))
    for q in T['beats']:
        if q['sec'] in block: beats.append(dict(q,start=round(q['start']+o,3)))
    for q in block: secs.append(dict(sec=q,t0=round(max(t,S[q]['t0']+o),3)))
    for fs,fe,p,ss,v in amb:
        if fe>n0 and fs<n0+d:
            fs2=max(fs,n0); fe2=min(fe,n0+d)
            if fe2-fs2>0.4: ac.append([round(fs2+o,3),round(fe2+o,3),p,ss+(fs2-fs),v])
    t+=d
ac=[[a,b,os.path.abspath(f'{E}/amb/'+os.path.basename(p)),ss,v] for a,b,p,ss,v in ac]; gone=sorted({os.path.basename(x[2]) for x in ac if not os.path.exists(x[2])}); ac=[x for x in ac if os.path.exists(x[2])]; print('no ambience file, dropped:',gone)
for i,s in enumerate(secs): s['t1']=secs[i+1]['t0'] if i+1<len(secs) else round(t,3)
mc=[];off={};cur=None;k=0
for s in secs:
    m=C.get('music_map',{}).get(s['sec'])
    if m is None and (cur is None or s['t0']-mc[-1][0]>=C.get('block',120)): m=C['music'][k%len(C['music'])]; k+=1
    if m and m!=cur: 
        if mc: mc[-1][1]=s['t0']; off[cur]=off.get(cur,0)+mc[-1][1]-mc[-1][0]
        mc.append([s['t0'],0,os.path.abspath(m),off.get(m,0)]); cur=m
mc[-1][1]=round(t,3)
import subprocess
dur=lambda f: float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout)
for c in mc: c[3]=round(c[3]%max(1,dur(c[2])-20),2)
json.dump(dict(total=round(t,3),beats=beats,sections=secs),open(f'{O}/timeline.json','w'),indent=1)
json.dump(mc,open(f'{O}/music_cues.json','w'),indent=0); json.dump(ac,open(f'{O}/amb_cues.json','w'))
json.dump(dict(name=C['name'],tag=C['tag'],total=round(t,3),segs=segs),open(f'{O}/full.json','w'),indent=1)
print('total',round(t,2),'beats',len(beats),'amb',len(ac),'music',[(round(a),round(b),os.path.basename(p)) for a,b,p,_ in mc])
