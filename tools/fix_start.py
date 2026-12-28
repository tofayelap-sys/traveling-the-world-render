# fix_start.py EP : keep a clip away from its bad middle part: {key:(bad_from,bad_to)}
import json,sys
B={'38330469':(9,23)};f=sys.argv[1]+'/edl_ch1.json';E=json.load(open(f));A=json.load(open(sys.argv[1]+'/edl_all.json'));n={}
for s in E['shots']:
    if s['key'] in B:
        a,b=B[s['key']];i=n.get(s['key'],0)
        if s['start']+s['dur']*s['speed']>a and s['start']<b: s['start']=b+0.3+(i%2)*2.4;n[s['key']]=i+1;print(s['pid'],s['start'],s['dur'])
json.dump(E,open(f,'w'),indent=1)
