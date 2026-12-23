# plan_aus.py : writes aus01/plan.json from the compact section table below. Keys are in narration order.
# Line: section | card title / sub | music | keys (prefix abbreviations in AB)
import re,json,sys
AB=dict(ob='australian_outback',wa='western_australia',nt='northern_territory_australia',bm='blue_mountains_australia',gbr='great_barrier_reef',
 gor='great_ocean_road',tas='tasmania',qld='queensland',bb='bondi_beach',gc='gold_coast',mel='melbourne',syd='sydney',au='australia',by='byron_bay',
 fre='fremantle',per='perth',kal='kalbarri',sb='shark_bay',mag='magnetic_island',fr='fraser_island',dar='darwin_australia',kar='karijini',pin='pinnacles_desert',
 pk='pink_lake',ade='adelaide',hw='humpback_whale',ap='twelve_apostles',dt='daintree_rainforest',af='australian_forest',eu='eucalyptus',br='bush_road',
 gs='great_white_shark',jf='jellyfish',ds='dust_storm',it='iron_ore_train',sf='sheep_farm',wf='wheat_field',sc='sugar_cane_field',gh='galloping_horse',
 cf='clownfish',mw='milky_way',sl='salt_lake',bf='bushfire',bt='burnt_forest',ay='ayers_rock',cp='campfire_night',ss='sailing_ship',cas='cassowary',
 kook='kookaburra',cock='cockatoo',big='big_wave_surfing',gp='goldpan',roo='roo',brum='brumby',rs='redback_spider')
def ex(t):
    m=re.match(r'([a-z_]+?)(\d+)$',t); return AB.get(m[1],m[1])+m[2] if m else t
T=open('aus01/plan_table.txt').read().split('\n'); S={}; chs=[]
for l in T:
    if not l.strip() or l[0]=='#': continue
    sec,card,mus,keys=[x.strip() for x in l.split('|')]
    d=dict(keys=[ex(k) for k in keys.split()],music=mus)
    if card: a,_,b=card.partition(' / '); d['card']=[a.strip(),b.strip()]
    S[sec]=d
for i in range(1,8): chs.append([s for s in S if s.startswith(f'P{i} ')])
W=json.load(open('aus01/plan_misc.json'))
hd=[]
pr={l.split('\t')[0]:l.split('\t') for l in open('aus01/probe/probe.tsv')}
k2={l.split()[1]:l.split()[0] for l in open('aus01/candidates.txt') if len(l.split())>1}
allk={k for d in S.values() for k in d['keys']}
FB=[ex(k) for k in W['fallback'].split()]
for k in sorted(allk|set(FB)):
    if k not in k2: print('UNKNOWN',k); continue
    p=pr.get(k2[k])
    if not p: print('NOPROBE',k); continue
    if int(p[1])<3840: hd.append(k)
notes={}
for g,txt in W['notes']:
    for k in g.split(): notes[ex(k)]=txt
json.dump(dict(name='AUSTRALIA_4K',reserve={},reuse=bool(W.get('reuse')),max_reuse=W.get('max_reuse',1),sections=S,fallback=FB,hd_ok=hd,notes=notes,chapters=chs),open('aus01/plan.json','w'),indent=1)
print('sections',len(S),'keys',len(allk),'hd',len(hd))
