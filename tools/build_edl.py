import json,sys,importlib.util,collections
ep,name=sys.argv[1],sys.argv[2]
sp=importlib.util.spec_from_file_location('s',f'{ep}/shots.py'); S=importlib.util.module_from_spec(sp); sp.loader.exec_module(S)
T=json.load(open(f'{ep}/timeline.json')); total=T['total']
P={}
for l in open(sys.argv[3] if len(sys.argv)>3 else '/home/user/traveling-the-world-render/ep01/probe/probe.tsv'):
    i,w,h,f,d,u=l.rstrip('\n').split('\t'); P[i]=(int(w),int(h),int(f),float(d or 0),u)
starts={b['id']:b['start'] for b in T['beats'] if b['id']!='BREATH'}
blocks=S.B; shots=[]; warn=[]; USED={}
for k,(pid,seq) in enumerate(blocks):
    a=0 if k==0 else starts[pid]-0.25
    b=total if k==len(blocks)-1 else starts[blocks[k+1][0]]-0.25
    L=b-a; s=sum(x[2] for x in seq); f=L/s
    for (c,st,d,mv,ex) in seq:
        dd=round(d*f,3)
        w,h,fps,cd,u=P[c]
        if w<3840 or h<2160: warn.append(f'NOT4K {c}')
        if not(1<=dd<=8): warn.append(f'{pid} {c} dur {dd}')
        if st+dd>cd-0.2: 
            st2=max(0,cd-0.25-dd); st=round(st2,2)
        U=USED.setdefault(c,[])
        def free(x): return all(x+dd<=a+0.3 or x>=b-0.3 for a,b in U) and x+dd<=cd-0.2
        if not free(st):
            cands=[i*0.25 for i in range(int((cd-dd)/0.25)+1) if free(i*0.25)]
            if cands: st2=min(cands,key=lambda x:abs(x-st)); st=round(st2,2)
            else:
                done=False
                for fc,fnote in sorted(getattr(S,'FALLBACK',[]),key=lambda x:len(USED.get(x[0],[]))):
                    fw,fh,ffps,fcd,fu=P[fc]; FU=USED.setdefault(fc,[])
                    fc_c=[i*0.25 for i in range(int(max(0,fcd-dd-0.2)/0.25)+1) if all(i*0.25+dd<=a+0.3 or i*0.25>=b-0.3 for a,b in FU)]
                    if fc_c and dd<=fcd-0.2:
                        warn.append(f'FALLBACK {pid} {c}->{fc}'); c,u,fps,cd,st=fc,fu,ffps,fcd,fc_c[0]; U=FU
                        ex=dict(ex); ex.pop('note',None)
                        if fnote: ex['note']=fnote
                        done=True; break
                if not done: warn.append(f'NOFREE {pid} {c} dur {dd:.1f} clip {cd:.1f}')
        U.append((st,st+dd))
        sh={'id':c,'url':u,'start':st,'dur':dd,'move':mv,'beat':pid,'fps':fps}
        if 'text' in ex: sh['text']=[{'t':ex['text'],'sub':ex.get('sub',''),'at':0.5}]
        if 'note' in ex: sh['note']=ex['note']
        if 'fade_out' in ex: sh['fade_out']=ex['fade_out']
        shots.append(sh)
shots[0]['fade_in']=0.8
# overlap check: same clip, overlapping windows
use=collections.defaultdict(list)
for s in shots: use[s['id']].append((s['start'],s['start']+s['dur'],s['beat']))
for c,ws in use.items():
    for i in range(len(ws)):
        for j in range(i+1,len(ws)):
            if ws[i][0]<ws[j][1]-0.5 and ws[j][0]<ws[i][1]-0.5: warn.append(f'overlap {c} {ws[i][2]} {ws[j][2]}')
t=0
for s in shots: s['t0']=round(t,3); t+=s['dur']
json.dump({'name':name,'shots':shots,'total':total},open(f'{ep}/edl.json','w'),indent=0)
print(len(shots),'shots',round(t,2),'s; min',min(s['dur'] for s in shots),'max',max(s['dur'] for s in shots))
print('\n'.join(warn))
