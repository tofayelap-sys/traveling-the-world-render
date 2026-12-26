# amb_chn.py EP : ambience bed per shot from the shot's key group + plan sfx (EP/sfx_table.txt: "SEC|name|offset|vol") -> EP/amb_cues.json
import json,sys,os,re
E=sys.argv[1]; J=json.load(open(f'{E}/edl_all.json'))['shots']; A=os.path.abspath(f'{E}/amb')
def f(n):
    for x in ('.wav','.ogg','.flac','.mp3'):
        if os.path.exists(f'{A}/{n}{x}'): return f'{A}/{n}{x}'
G=[('underwater',r'whaleshar|coralreef|laketanga1$|xcichlid'),
 ('storm',r'xthunder'),('fire',r'xcampfire|xlava|volcano1[45]$'),
 ('night',r'xmilky|xnight|pxhyena'),
 ('beach',r'zanzibar|pxzanzi|nungwi|stonetown[2-5789]$|xdhow|pxdhow|seaweed|tanzania5$|daressala[46]$|xfootprint(13|16|17)$|xwarship'),
 ('ship',r'xsteam|laketanga|lakevicto|xfisher'),
 ('train',r'xelectric'),('stadium',r'xstadium|xmarathon'),('cabin',r'xsmallplan[1268]?'),
 ('bees',r'xbees'),
 ('water',r'xmuddy|crocodile|hippo|xjungleriv|xmangrove|tarangire7|pxeleph52|flamingo|ngorongor1[07]$|xsafari3'),
 ('snow',r'kilimanja|xglacier|xmountains|mountmeru|volcano|xcrater|xcanyon|xdunes|lakenatro|xsaltlake|xfootprint14|ngorongor7|leopard9'),
 ('forest',r'xrainfores|chimpanze|pxchimp|arusha1[23]|xcoffee|xbanana|xtortoise|tanzania8'),
 ('crowd',r'africanma|africanch|africandr|xafricanwo|xpeanuts1$|spices|africanvi|maasai(3|12|13)|xkenya'),
 ('city',r'daressala|arusha|stonetown|xnairobi|tanzania1$|xnarrow|xuganda'),
 ('room',r'xoldmap|xgem|xskull|xwoodendoo|xrat|xarchaeo|xpeanut'),
 ('cattle',r'xcattle'),
 ('plain',r'.')]
BED=dict(underwater=[('underwater',.7)],storm=[('rain',.5),('wind_strong',.3)],fire=[('fire',.5),('night_insects',.2)],night=[('night_insects',.7)],
 beach=[('waves',.7)],ship=[('waves',.55),('rope',.2)],train=[('train',.5)],stadium=[('crowd_murmur',.6)],cabin=[('propplane',.35)],bees=[('forest_day',.5)],
 water=[('river',.5),('forest_day',.3)],snow=[('wind_soft',.8)],forest=[('forest_day',.8)],crowd=[('crowd_murmur',.5)],city=[('city_hum',.6)],
 room=[('cave_room',.45)],cattle=[('wind_soft',.4),('forest_day',.4)],plain=[('wind_soft',.45),('forest_day',.5)])
def cls(k):
    for c,p in G:
        if re.search(r'^('+p+')',k): return c
    return 'city'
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
