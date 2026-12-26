# amb_hrv.py EP : ambience bed per shot from the shot's key group + plan sfx (EP/sfx_table.txt: "SEC|name|offset|vol") -> EP/amb_cues.json
import json,sys,os,re
E=sys.argv[1]; J=json.load(open(f'{E}/edl_all.json'))['shots']; A=os.path.abspath(f'{E}/amb')
def f(n):
    for x in ('.wav','.ogg','.flac','.mp3'):
        if os.path.exists(f'{A}/{n}{x}'): return f'{A}/{n}{x}'
G=[('storm',r'storm|lightning|island4'),
 ('cavewater',r'cave|cannon22'),('buzz',r'tesla'),
 ('stadium',r'football'),('propwind',r'skydiving'),
 ('water',r'plitvice|krka[1-8]$|krka1[147]|krkap|pxcroatia85|pxcroatia87|niagara'),
 ('snow',r'winter|velebit|mountain|pxcroatia(98|123|88|56|60|70)$|eagle|motovun11|krka13'),
 ('forest',r'brown|wolf|lynx|olive|vineyard|motovun|lavender|cabbage(4|17|24)|truffle(5|24)|dalmatian|pxcroatia(96|108|74|129|130|55)|wind|mausoleum|primosten4|horse|brac5|salt|pigeons(8|9|16)'),
 ('crowd',r'dubrovnik(5|13|18|19|30)$|split(3|8|10|19)$|splitcroat(2|6|10)$|zagreb|pigeons|cabbage1$|zadar3$|pxcroatia(131|136|145)$|dubrovnik(17|2|21|10)$'),
 ('tram',r'pxcroatia135'),
 ('room',r'fountain|necktie|fingerprin|gold|truffle|oysters(2|4|8|10|14)$|prosciutto|cannon(2|11|17|23)|pxcroatia(69|58|81|113)$'),
 ('ship',r'sailboat|tall|cannon8|croatia17$|hvar(8|17)$|fisherman|zadar(6|18)$|oysters|pxcroatia126|extra1[0-5]'),
 ('city',r'split|pula|amphi|extra|rijeka2'),
 ('beach',r'.')]
BED=dict(storm=[('waves',.7),('wind_strong',.5)],cavewater=[('cave_room',.7)],buzz=[('cave_room',.4)],stadium=[('crowd_murmur',.6)],propwind=[('wind_strong',.5)],
 water=[('waterfall',.45),('forest_day',.25)],snow=[('wind_soft',.8)],forest=[('forest_day',.7)],crowd=[('crowd_murmur',.4),('city_hum',.2)],tram=[('tram',.5)],
 room=[('cave_room',.35)],ship=[('waves',.5),('rope',.2)],city=[('city_hum',.45),('wind_soft',.2)],beach=[('waves',.45)])
def cls(k):
    for c,p in G:
        if re.search(r'^('+p+')',k): return c
    return 'beach'
runs=[]
for s in J:
    c=cls(s['key'])
    if runs and runs[-1][2]==c: runs[-1][1]=s['t0']+s['dur']
    else: runs.append([s['t0'],s['t0']+s['dur'],c])
cues=[]
for a,b,c in runs:
    for n,v in BED[c]: cues.append([round(max(0,a-.25),3),round(b+.25,3),f(n),round(a%40,2),v])
st={b['id']:b['start'] for b in json.load(open(f'{E}/timeline.json'))['beats']}
for s in J: st.setdefault(s['sec'],s['t0'])
if os.path.exists(f'{E}/sfx_table.txt'):
    for l in open(f'{E}/sfx_table.txt'):
        if not l.strip() or l[0]=='#': continue
        sec,where,n,v,d=l.strip().split('|')  # where: seconds offset, or the first shot with this key in the section
        p=f(n)
        if not p: print('no sound',n); continue
        try: t=st[sec]+float(where)
        except ValueError:
            m=[x for x in J if sec in (x['sec'],x['pid']) and x['key']==where]
            if not m: print('no shot',sec,where); continue
            t=m[0]['t0']+.3
        cues.append([round(t,3),round(t+float(d),3),p,0,float(v)])
json.dump(cues,open(f'{E}/amb_cues.json','w'))
from collections import Counter
print(len(cues),Counter(c for _,_,c in runs))
