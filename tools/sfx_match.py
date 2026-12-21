# sfx_match.py EP : rebuild EP/amb_cues.json so ambience and SFX match the footage of EACH shot.
# Needs EP/edl_all.json, EP/plan.json and EP/slugs.tsv ("pexelsid<TAB>pexels-slug", the words of the Pexels page URL).
# Beds per shot come from the clip's slug (river/underwater/rain/aerial wind/night/forest).
# plan.json section sfx [[name,offset,vol],...] are kept only when the shot under them shows a matching scene:
#   splash/zap -> water shot, thunder -> rain/storm shot, mosquito -> mosquito shot; impact/heartbeat are score
#   (non-diegetic) and always kept. A one-shot with no matching shot in its section is dropped (listed in output).
import json,sys,os,re
E=sys.argv[1]; A=os.path.abspath(f'{E}/amb')
J=json.load(open(f'{E}/edl_all.json'))['shots']; P=json.load(open(f'{E}/plan.json'))
slug={l.split('\t')[0]:l.rstrip('\n').split('\t')[1] for l in open(f'{E}/slugs.tsv') if '\t' in l}
def has(s,*w): return any(re.search(r'(^|-)'+x+r's?(-|$)',s) for x in w)
OV=dict(l.rstrip('\n').split('\t')[:2] for l in open(f'{E}/bed_overrides.tsv') if '\t' in l) if os.path.exists(f'{E}/bed_overrides.tsv') else {}  # pexelsid<TAB>class, checked by eye
def cls(i):
    if i in OV: return OV[i]
    s=slug.get(i,'')
    if has(s,'ambulance','paramedic','paramedics','emt'): return 'street'
    if has(s,'hospital','patient','doctor','nurse','syringe','syringes','vaccine','iv','intravenous','clinic','monitor','laboratory','medicine','vials','injection','jar','eggs','egg'): return 'indoor'
    if has(s,'underwater','aquarium','fish','shoal','eel'): return 'underwater'
    if has(s,'rain','rainy','raindrop','rainfall','storm','drench','rains'): return 'rain'
    if has(s,'fire','wildfire','smoke','burnt','burned','charred','scorched'): return 'fire'
    if has(s,'beach','shore','sand'): return 'beach'
    if has(s,'cattle','cows','cowboys','pasture','farm','savanna','savannah','grassland','plains'): return 'field'
    if has(s,'deforestation','deforested','plantation','clearing','clearcut','stumps','chainsaw','logs'): return 'wind'
    if has(s,'aerial','drone','canopy-viewed','from-above'): return 'aerial_water' if has(s,'river','water','flooded','waterfall','canoe','rio') else 'aerial'
    if has(s,'river','stream','water','boat','canoe','rio','waterfall','pond','serpent-gliding','capybaras-by-river','crocodile-camouflaged','strider'): return 'water'
    if has(s,'shadows','night','bat','nighttime','nuit','twilight','dark','nocturnal'): return 'night'
    return 'forest'
BED={'underwater':[('underwater',0.9)],'rain':[('rain',0.9),('forest_day',0.3)],'wind':[('wind_soft',0.9)],
     'aerial':[('wind_soft',0.7),('forest_day',0.35)],'aerial_water':[('wind_soft',0.6),('river',0.4)],
     'water':[('river',0.8),('forest_day',0.4)],'night':[('night_insects',0.9)],'fire':[('fire',0.9),('wind_soft',0.4)],'beach':[('waves',0.9)],'field':[('wind_soft',0.8)],'forest':[('forest_day',0.9)],'indoor':[('city_hum',0.18)],'street':[('city_hum',0.55)],'market':[('crowd_murmur',0.6)],'storm':[('wind_strong',0.6)],'quiet':[('city_hum',0.15)],'calm':[('river',0.5)]}
NEED={'splash':{'water','underwater','aerial_water','calm'},'zap':{'water','underwater','quiet'},'thunder':{'rain','storm'},
      'mosquito':None}
cues=[]; runs=[]
for s in J:
    c=cls(s['id'])
    if runs and runs[-1][2]==c and abs(runs[-1][1]-s['t0'])<0.01: runs[-1][1]=s['t0']+s['dur']
    else: runs.append([s['t0'],s['t0']+s['dur'],c])
for a,b,c in runs:
    for name,vol in BED[c]: cues.append([round(max(0,a-0.25),3),round(b+0.25,3),f'{A}/{name}.wav',round(a,2),vol])
dropped=[]; secstart={}
for s in J: secstart.setdefault(s['sec'],s['t0'])
for sec,t0 in secstart.items():
    for name,off,vol in P['sections'][sec].get('sfx',[]):
        t=t0+off; sh=next((x for x in J if x['t0']<=t<x['t0']+x['dur']),None)
        if sh is None: continue
        need=NEED.get(name,'any'); ok=True
        if need=='any': pass
        elif need is None:
            ok='mosquito' in slug.get(sh['id'],'')
            if not ok:
                alt=[x for x in J if x['sec']==sec and 'mosquito' in slug.get(x['id'],'')]
                if alt: x=min(alt,key=lambda x:abs(x['t0']-t)); t=x['t0']+0.5; ok=True
        else:
            ok=cls(sh['id']) in need
            if not ok:  # move to the nearest matching shot in the same section
                alt=[x for x in J if x['sec']==sec and cls(x['id']) in need]
                if alt: x=min(alt,key=lambda x:abs(x['t0']-t)); t=x['t0']+min(1.0,x['dur']/3); ok=True
        if ok: cues.append([round(t,3),round(t+3,3),f'{A}/{name}.wav',0,vol])
        else: dropped.append((sec,name,round(t,1),slug.get(sh['id'],'')))
json.dump(cues,open(f'{E}/amb_cues.json','w'))
from collections import Counter
print('beds',Counter(c for _,_,c in runs)); print('dropped',dropped)
