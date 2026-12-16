# plan14.py EP NAME : shot-list based EDL (one script shot = one footage shot, fixed durations from shots.json)
# Inputs: EP/shots.json (k,dur,vis,q,sfx,vo), EP/lib_old.json (verified 4K clips of earlier eps, with tags),
#         EP/probe/probe.tsv (+ EP/newtags.json {id:[tags]}), EP/visual_ok.json optional {id: false} to drop clips
# Output: EP/edl_all.json, EP/edl_chN.json (10 chapters of 9 min), EP/match_report.tsv
import json,sys,re,collections,random
E,NAME=sys.argv[1],sys.argv[2]; random.seed(14)
RULES=[  # (tag, regex) most specific first; a shot's tag list = all matching tags in this order
 ('jaguar',r'jaguar|big cat|panther'),('anaconda',r'anaconda|boa\b|serpent'),('snake',r'snake|viper|fer-de-lance'),
 ('caiman',r'caiman|crocodile|alligator'),('eel',r'\beels?\b'),('piranha',r'piranha'),
 ('dolphin',r'dolphin|boto'),('otter',r'otter'),('capybara',r'capybara'),('tapir',r'tapir'),('sloth',r'sloth'),
 ('monkey',r'monkey|howler|capuchin|marmoset|tamarin|primate'),('macaw',r'macaw'),('toucan',r'toucan'),
 ('parrots',r'parrot|hoatzin|bird'),('hummingbird',r'hummingbird'),('eagle',r'eagle|harpy|hawk|raptor|kingfisher'),
 ('frog',r'frog|toad'),('ants',r'\bants?\b|leafcutter|termite'),('spider',r'tarantula|spider|scorpion'),
 ('butterfly',r'butterfl|moth|katydid|insect|beetle'),('iguana',r'iguana|lizard|turtle'),('bat',r'\bbats?\b'),
 ('mushroom',r'mushroom|fungus|fungi'),('fish',r'arapaima|fish|catfish|shark|stingray|underwater'),
 ('campfire',r'campfire|torch|candle|embers|bonfire|cooking fire'),('fire',r'fire|burning|smoke|flames|blaze'),
 ('cattle',r'cattle|\bcows?\b|ranch|pasture'),('deforestation',r'deforest|chainsaw|logging|clear-?cut|stump|bulldozer|soy|pasture|palm plantation'),
 ('mining',r'gold|mining|mine\b|mercury|sluice|dredge'),('drought',r'drought|riverbed|cracked|dry |dried|low water'),
 ('ruins',r'ruin|temple|pyramid'),('pottery',r'pottery|ceramic|clay|shard|\burn'),
 ('digging',r'\bdig|excavat|trench|archaeolog|trowel|shovel|ditch'),('soil',r'soil|terra preta|charcoal|dirt|black earth|mud'),
 ('carving',r'carving|petroglyph|engrav|rock art|stone face|glyph'),('steam',r'steam|boiling|hot spring'),
 ('waterfall',r'waterfall|cascade'),('rapids',r'rapids|white ?water|tidal bore|pororoca|wave'),
 ('lightning',r'lightning|thunder|storm'),('rain',r'\brain\b|raindrop|drops|downpour|rainfall'),('mist',r'mist|fog|cloud'),
 ('sunrise',r'sunrise|dawn|golden hour|morning'),('sunset',r'sunset|dusk|evening'),('fireflies',r'firefl|glow'),
 ('night',r'night|dark|moon|stars'),('helicopter',r'helicopter'),('airplane',r'plane|airplane|flight|cockpit|aircraft'),
 ('map',r'\bmaps?\b|compass|chart|notebook|journal|paper'),('earth',r'satellite|globe|space|orbit|earth from'),
 ('lab',r'scientist|microscope|lab|sample|research'),('weaving',r'weav|basket'),('cacao',r'cacao|chocolate|cocoa'),
 ('village',r'village|stilt|houses|town|manaus|city|market|port'),('canoe',r'canoe|paddl|kayak|dugout'),
 ('boat',r'boat|ship|outboard|cruise|ferry'),('swamp',r'swamp|flooded|igap|v[aá]rzea|wetland|marsh'),
 ('flashlight',r'headlamp|flashlight|lantern'),('hiking',r'walk|hik|boots|explorer|footstep|trek|machete|person|man |woman|people|hands?'),
 ('riverAerial',r'aerial.*river|river.*aerial|drone.*river|river.*drone|meander|bend|confluence'),
 ('river',r'river|stream|creek|water|lake'),('canopyAerial',r'aerial|drone|canopy|above|overhead|bird.s.eye|top view'),
 ('bigTree',r'\btrees?\b|roots|trunk|kapok|liana|vine|bark|buttress'),('forestFloor',r'leaf|leaves|macro|moss|fern|floor'),
 ('rainforest',r'jungle|forest|rainforest|green'),
]
CRX=[(t,re.compile(r,re.I)) for t,r in RULES]
def classify(text): return [t for t,r in CRX if r.search(text)]
NEWMAP={'riverBoat':['boat','river'],'junglePath':['hiking','rainforest'],'cloudForest':['mist','rainforest'],
 'ruinsJungle':['ruins'],'storm':['lightning','rain'],'earth':['earth'],'compass':['map'],'tarantula':['spider'],
 'cacao':['cacao'],'machete':['hiking'],'swamp':['swamp','river'],'canoe':['canoe','river'],'drought':['drought'],
 'steam':['steam'],'cattle':['cattle','deforestation'],'eel':['eel'],'otter':['otter'],'digging':['digging','soil']}
# ---- clip library
NT=json.load(open(f'{E}/newtags.json'))
P={};TAGS=collections.defaultdict(set)
for i,v in json.load(open(f'{E}/lib_old.json')).items():
    try: d=float(v['dur'] or 0)
    except ValueError: d=0
    if d<5.5: continue
    P[i]=(int(float(v['fps'])),d,v['url'])
    for t in v['tags']: TAGS[i].update(classify(t.replace('POOL:','').replace('-',' ')) or [])
try:
    for l in open(f'{E}/probe/probe.tsv'):
        x=l.rstrip('\n').split('\t')
        if len(x)<6: continue
        try:
            if (int(x[1])>=3840 or (int(x[1])>=1920 and 'jaguar' in NT.get(x[0],[]))) and int(x[1])>int(x[2]) and float(x[4] or 0)>=5.5: P[x[0]]=(int(float(x[3])),float(x[4]),x[5])
        except ValueError: pass
except FileNotFoundError: pass
for i,ts in NT.items():
    for t in ts: TAGS[i].update(NEWMAP.get(t,classify(t) or [t]))
try: BAD={k for k,v in json.load(open(f'{E}/visual_ok.json')).items() if v is False}
except FileNotFoundError: BAD=set()
POOL=collections.defaultdict(list)
for i in P:
    if i in BAD: continue
    for t in TAGS.get(i,()): POOL[t].append(i)
# ---- assignment
S=json.load(open(f'{E}/shots.json')); USED=collections.defaultdict(list); shots=[]; rep=[]; lastc=None
def window(c,dd):
    fps,cd,u=P[c]; opts=[x*0.5 for x in range(int(max(0,cd-dd-0.3)/0.5)+1)]; random.shuffle(opts)
    for st in sorted(opts,key=lambda s:min([abs(s-a) for a,b in USED[c]] or [99]),reverse=True):
        if all(st+dd<=a or st>=b for a,b in USED[c]): return st
    return None
t0=0.0
for s in S:
    q=s['q'] if isinstance(s['q'],str) else ' '.join(s['q'])
    want=classify(s['vis']+' '+q); prim=want[0] if want else 'rainforest'
    got=None
    for rank,tg in enumerate(want+['rainforest','canopyAerial']):
        cs=sorted([c for c in POOL.get(tg,[]) if c!=lastc and P[c][1]>=s['dur']+0.3],key=lambda c:(len(USED[c]),random.random()))
        for c in cs:
            st=window(c,s['dur'])
            if st is not None: got=(c,st,tg,rank); break
        if got: break
    if not got:
        c=random.choice([c for c in POOL['rainforest'] if P[c][1]>=s['dur']+0.3]); got=(c,round(random.uniform(0,P[c][1]-s['dur']-0.3),1),'REUSE',99)
    c,st,tg,rank=got; USED[c].append((st,st+s['dur'])); lastc=c; fps,cd,u=P[c]
    ch=min(10,s['min']//9+1)
    shots.append({'id':c,'url':u,'start':st,'dur':float(s['dur']),'move':'none','beat':s['k'],'fps':fps,'tag':tg,'ch':ch,'t0':round(t0,3)})
    rep.append(f"{s['k']}\t{prim}\t{tg}\t{rank}\t{c}\t{s['vis'][:70]}"); t0+=s['dur']
shots[0]['fade_in']=1.0; shots[-1]['fade_out']=2.5
json.dump({'shots':shots,'total':round(t0,3)},open(f'{E}/edl_all.json','w'),indent=0)
for ch in range(1,11):
    ss=[s for s in shots if s['ch']==ch]; a0=ss[0]['t0']; a1=ss[-1]['t0']+ss[-1]['dur']
    json.dump({'name':f'{NAME}_ch{ch}','a0':round(a0,3),'a1':round(a1,3),'audio':f'audio_ch{ch}.m4a','shots':ss},open(f'{E}/edl_ch{ch}.json','w'),indent=0)
open(f'{E}/match_report.tsv','w').write('\n'.join(rep)+'\n')
exact=sum(1 for r in rep if r.split('\t')[1]==r.split('\t')[2])
print(len(shots),'shots',round(t0,1),'s; exact-tag',exact,'; unique clips',len(set(s['id'] for s in shots)),'; library',len(P))
print('pool sizes',{k:len(v) for k,v in sorted(POOL.items())})
