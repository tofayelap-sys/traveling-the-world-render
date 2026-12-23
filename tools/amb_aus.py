# amb_aus.py EP : ambience bed per shot from the shot's key group + plan sfx (EP/sfx_table.txt: "SEC|name|offset|vol") -> EP/amb_cues.json
import json,sys,os,re
E=sys.argv[1]; J=json.load(open(f'{E}/edl_all.json'))['shots']; A=os.path.abspath(f'{E}/amb')
def f(n):
    for x in ('.wav','.ogg','.flac','.mp3'):
        if os.path.exists(f'{A}/{n}{x}'): return f'{A}/{n}{x}'
G=[('under','great_barrier|clownfish|manta|jellyfish|great_white|turtle|reef|seat|nemo|shark_bay(6|11|13|18)$|humpback_whale5'),
 ('sea','byron|bondi|gold_coast(4|9|11|14|15|23|7)|great_ocean|cliff|kalbarri|big_wave|fraser|magnetic|western_australia|darwin|cairns|hatch|tasmania(17|19)|twelve|shark_bay|humpback|whitsunday|tship|sailing|guard|pelican12|adelaide14|bare'),
 ('city','sydney|australia\\d|bridge|opera|melbourne|mtram|coffee|barista|perth|queensland|brisbane|adelaide|hobart|canberra|fremantle|gold_coast|tasmania(4|1|2|15)$|suburb'),
 ('fire','bushfire|campfire|burnt_forest(4|12|17)'),('burnt','burnt'),
 ('fall','karijini15|blue_mountains_australia(12|15|17)$|daintree_rainforest9'),
 ('river','northern_territory_australia(2|6|9|13|14|17)|croc|goldpan|goldb|karijini11|kakadu|water|pelican|australian_outback7$|flood'),
 ('rain','rainy(3|4|7)'),
 ('forest','forest|eucalyptus|koala|cassowary|kookaburra|cockatoo|echidna|wombat|daintree|devil|magpie|blue_mountains|kangaroo|roo\\d|australian_forest|web|redback|snake|toad|rabbit|emu|lorikeet'),
 ('mine','mining|iron_ore|road_train'),('cave','cave|jail|opal|gem|armor'),
 ('night','milky|moon'),('space','earth|sat\\d'),
 ('farm','cattle|sheep|wheat|sugar|windmill|horse|brumby|plane|camel')]
BED=dict(under=[('underwater',.9)],sea=[('waves',.8),('wind_soft',.25)],city=[('city_hum',.7)],fire=[('fire',.9),('wind_soft',.3)],burnt=[('wind_soft',.8)],
 fall=[('waterfall',.7)],river=[('river',.6),('forest_day',.3)],rain=[('rain',.9)],forest=[('forest_day',.8)],mine=[('wind_soft',.6),('city_hum',.5)],cave=[('cave_room',.9)],
 night=[('night_insects',.7)],space=[('wind_soft',.3)],farm=[('wind_soft',.6),('forest_day',.25)],desert=[('wind_soft',.9)])
def cls(k):
    for c,p in G:
        if re.search(r'^('+p+')',k): return c
    return 'desert'
runs=[]
for s in J:
    c=cls(s['key'])
    if runs and runs[-1][2]==c: runs[-1][1]=s['t0']+s['dur']
    else: runs.append([s['t0'],s['t0']+s['dur'],c])
cues=[]
for a,b,c in runs:
    for n,v in BED[c]: cues.append([round(max(0,a-.25),3),round(b+.25,3),f(n),round(a%40,2),v])
st={}
for s in J: st.setdefault(s['sec'],s['t0'])
if os.path.exists(f'{E}/sfx_table.txt'):
    for l in open(f'{E}/sfx_table.txt'):
        if not l.strip() or l[0]=='#': continue
        sec,where,n,v,d=l.strip().split('|')  # where: seconds offset, or the first shot with this key in the section
        p=f(n)
        if not p: print('no sound',n); continue
        try: t=st[sec]+float(where)
        except ValueError:
            m=[x for x in J if x['sec']==sec and x['key']==where]
            if not m: print('no shot',sec,where); continue
            t=m[0]['t0']+.3
        cues.append([round(t,3),round(t+float(d),3),p,0,float(v)])
json.dump(cues,open(f'{E}/amb_cues.json','w'))
from collections import Counter
print(len(cues),Counter(c for _,_,c in runs))
