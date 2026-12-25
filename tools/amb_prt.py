# amb_chn.py EP : ambience bed per shot from the shot's key group + plan sfx (EP/sfx_table.txt: "SEC|name|offset|vol") -> EP/amb_cues.json
import json,sys,os,re
E=sys.argv[1]; J=json.load(open(f'{E}/edl_all.json'))['shots']; A=os.path.abspath(f'{E}/amb')
def f(n):
    for x in ('.wav','.ogg','.flac','.mp3'):
        if os.path.exists(f'{A}/{n}{x}'): return f'{A}/{n}{x}'
G=[('whale',r'whale(?!6$)|pxwhale'),('underwater',r'octo'),
 ('stormsea',r'storm|wave|pxport(4|31|12|64|1|9|53)$|naz(12|13|18|19|14|20)$|pxnaz5|pxalg5|coast21|pied(9|12|14|16)$|alg6$|pxstork(4|5|6|14)$|roca'),
 ('beach',r'naz|pxnaz|benag|alg|pxalg|pied|albu|coast|casc|porto?3$|pxporto|moniz|mad|pxmad|fboat|avei19|row|lagos|garden3|la1|la2|lb1|lb3|isl'),
 ('ship',r'ship|cara'),
 ('tram',r'tram|lis1[689]$|pxlis7$'),('fire',r'fire|candle|steel'),('cabin',r'plane|lb2'),
 ('cave',r'spir|skull|palace(3|8)|libr|typew|radio|stamp|map|globe|roul|barrel|tilep|glass|spir|mon(15|10|7)$|fati7|teac|gold'),
 ('steam',r'steam|pxaz4|furn(1|2|7)$'),('kitchen',r'nata|stew|cod|cork3|pepper|cinn|wine7|chees|orang'),
 ('water',r'garden(8|10|13)|lv|pxport(11|16|28|38|71|41|40|43)$|pxmad1|gorge|douro(9|10|1|3|20|21|22|23|11|12)$|port\d|dluis|avei|mon13|village(10|3)$|pxport79'),
 ('crowd',r'crowd|ball|funch|alfa5|town|evora1$|carn|knight|pxlis6|cobble|coim(8|11)'),
 ('horse',r'horse'),('mount',r'arieiro|castle|serra|evora6|sintra|pxlis(9|14|23|24|36)$|palace1|saraz|alen|village|mon'),
 ('forest',r'cork|roost|grape|douro|alen|rhino|eleph|wolf|stone|furn|az|pxaz|sete|hydra|garden|stork|pxstork|palace6|laund|viana2|alfa|laur|forest|viana'),
 ('bridge',r'bridge|pxlis(5|11|13|16|25|26|27|28|34|35|37|42|43)$'),
 ('city',r'.')]
BED=dict(whale=[('underwater',.7),('whale',.7)],underwater=[('underwater',.7)],stormsea=[('waves',1.0),('wind_strong',.25)],beach=[('waves',.7)],ship=[('waves',.6),('rope',.35)],
 tram=[('tram',.55),('city_hum',.3)],fire=[('fire',.5)],cabin=[('propplane',.35),('wind_soft',.4)],cave=[('cave_room',.7)],steam=[('sizzle',.25),('wind_soft',.5)],
 kitchen=[('sizzle',.4),('crowd_murmur',.3)],water=[('river',.55),('forest_day',.25)],crowd=[('crowd_murmur',.55)],horse=[('gallop',.5),('wind_soft',.3)],
 mount=[('wind_soft',.8),('forest_day',.25)],forest=[('forest_day',.8)],bridge=[('city_hum',.7),('wind_soft',.4)],city=[('city_hum',.6)])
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
