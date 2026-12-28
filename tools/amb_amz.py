# amb_amz.py EP : EP/beds.txt "SEC|name:vol name:vol" (whole section) + EP/sfx_table.txt "PID|offset|name|vol|dur" -> amb_cues.json ; sounds in $SND
import json,sys,os
E=sys.argv[1]; A=os.environ.get('SND','/home/user/snd'); T=json.load(open(f'{E}/timeline.json')); C=[]
def f(n):
    for x in ('.wav','.ogg','.mp3'):
        if os.path.exists(f'{A}/{n}{x}'): return f'{A}/{n}{x}'
    raise SystemExit('no sound '+n)
B=dict(l.strip().split('|') for l in open(f'{E}/beds.txt') if l.strip())
for s in T['sections']:
    for x in B[s['sec'][3:]].split():
        n,v=x.split(':'); C.append([max(0,s['t0']-.25),s['t1']+.25,f(n),round(s['t0']%40,2),float(v)])
st={b['id']:b['start'] for b in T['beats']}
for l in open(f'{E}/sfx_table.txt'):
    if l.strip() and l[0]!='#':
        p,o,n,v,d=l.strip().split('|'); t=max(0,st[p]+float(o)); C.append([round(t,3),round(t+float(d),3),f(n),0,float(v)])
json.dump(C,open(f'{E}/amb_cues.json','w')); print(len(C),'cues')
