# cues14.py EP ASSETDIR : amb_cues.json (ambience matched to what each shot shows, by footage tag/clip) + music_cues.json
import json,sys,glob,os
E,A=sys.argv[1],sys.argv[2]
def snd(slug):
    f=glob.glob(f'{A}/sfx/{slug}.*'); return os.path.abspath(f[0]) if f else None
CITY=[('city_hum',.55),('waves',.2)]; MARKET=[('crowd_murmur',.6),('city_hum',.25)]; INSIDE=[('cave_room',.55)]
SEA=[('waves',.8),('wind_soft',.2)]; LAND=[('wind_soft',.6)]; HIGH=[('wind_strong',.6)]
TAGS={'istanbul':CITY,'galata':CITY,'dolmabahce':CITY,'bursa':CITY,'edirne':LAND,'ankara':HIGH,'flag':HIGH,
'bazaar':MARKET,'simit':MARKET,'cats':CITY,'kebab':MARKET+[('fire',.25)],'tea':MARKET+[('tea_pour',.4)],'coffee':MARKET,'sweets':MARKET,'carpet':MARKET,
'mosque':[('city_hum',.25),('wind_soft',.2)],'islam':[('cave_room',.3)],'dervish':[('cave_room',.3)],'konya':CITY,
'hagia':[('city_hum',.4),('wind_soft',.2)],'mosaic':INSIDE,'cistern':INSIDE,'tunnel':INSIDE,'cave':INSIDE,'topkapi':[('city_hum',.35),('wind_soft',.25)],'hammam':INSIDE,
'coast':SEA,'kas':SEA,'kekova':SEA,'antalya':SEA,'sea':[('waves',1.0),('wind_strong',.4)],'lycia':SEA,
'cappadocia':LAND,'ancient':LAND,'gobekli':LAND,'nemrut':HIGH,'roman':LAND,'ephesus':LAND,'pamukkale':LAND,'mardin':LAND,'village':LAND,'horses':LAND,'tulip':LAND,
'mountains':HIGH,'stars':[('wind_soft',.35)],'carving':LAND,'blacksea':[('wind_soft',.4),('river',.35)],'sumela':[('wind_soft',.4),('river',.3)],
'battle':[('wind_strong',.45),('fire',.3),('thunder',.35)],'rumeli':[('waves',.4),('wind_soft',.3)],'canakkale':[('wind_strong',.5),('waves',.3)],
'night':[('city_hum',.4)],'rescue':[('wind_strong',.4),('thunder',.25)],'paraglide':HIGH}
CLIP={}
for i in '8860809 13061902 18239670 12749864'.split(): CLIP[i]=[('river',.9)]
for i in '34491518 4765799 4423711 31421929 30493711 30493717 1899131 30493727 9667142 20209229 37294912 5767251 34807184 31589666 4106248 8677063 17795659 5842677 28776217 35594347 35007854 35008171'.split(): CLIP[i]=[('fire',.6)]
EDL=json.load(open(f'{E}/edl_all.json')); amb=[]; miss=set()
for s in EDL['shots']:
    for slug,v in CLIP.get(s['id'],TAGS.get(s['tag'],LAND)):
        f=snd(slug)
        if not f: miss.add(slug); continue
        a,b=s['t0'],s['t0']+s['dur']
        prev=[x for x in amb if x[2]==f and abs(x[1]-a)<0.05]
        if prev: prev[0][1]=b
        else: amb.append([a,b,f,round(a%45,2),v])
# music: ordered PD pieces per chapter (music/order.txt lists slugs in chapter order)
pieces={os.path.splitext(os.path.basename(p))[0]:os.path.abspath(p) for p in glob.glob(f'{A}/music/*') if not p.endswith(('.tsv','.txt'))}
# music_order.txt: one line per chapter: "slug offset[; slug offset ...]" (several pieces share the chapter equally)
OL=[[p.split() for p in l.split(';')] for l in open(f'{E}/music_order.txt') if l.strip()]
chs={}
for s in EDL['shots']: chs.setdefault(s['ch'],[s['t0'],0]); chs[s['ch']][1]=s['t0']+s['dur']
mus=[]
for c,(a,b) in sorted(chs.items()):
    ps=OL[(c-1)%len(OL)]; L=(b-a)/len(ps)
    for k,p in enumerate(ps): mus.append([a+k*L,a+(k+1)*L,pieces[p[0]],float(p[1]) if len(p)>1 else 0])
json.dump(amb,open(f'{E}/amb_cues.json','w')); json.dump(mus,open(f'{E}/music_cues.json','w'))
print(len(amb),'amb cues',len(mus),'music cues','missing sfx:',sorted(miss)); print([os.path.basename(m[2]) for m in mus])
