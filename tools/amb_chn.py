# amb_chn.py EP : ambience bed per shot from the shot's key group + plan sfx (EP/sfx_table.txt: "SEC|name|offset|vol") -> EP/amb_cues.json
import json,sys,os,re
E=sys.argv[1]; J=json.load(open(f'{E}/edl_all.json'))['shots']; A=os.path.abspath(f'{E}/amb')
def f(n):
    for x in ('.wav','.ogg','.flac','.mp3'):
        if os.path.exists(f'{A}/{n}{x}'): return f'{A}/{n}{x}'
G=[('train','monorail|train|crh'),
 ('sea',r'hk(23|24|13)$|qingdao|sanya|fujian(1|15|17)$|ship|cship|hainan'),
 ('night',r'star|astro'),('space','earth'),
 ('rain',r'hk7$|rain'),
 ('fire',r'candle|fire(?!w)|steel'),
 ('mach',r'robot|press|concrete|ccrane|elev'),
 ('works',r'macau(3|4|5|6)$|fujian9|shanghai20|fujian12'),
 ('fw',r'firew'),
 ('river',r'yang\d|gorge|dam|barge|dolph|liriver|guilin|suzhou|zhu|hangzhou(?!1$)|sichuan(2|5|16)$|pagoda5|buff|fujian'),
 ('cave',r'tunnel|cave|terracotta(4|16|18|17|23)$|bars|merc|dunhuang(?!12$)|calli|sword|omap|comp|paper|silkf'),
 ('pit',r'terracotta|china7'),
 ('mount',r'huangshan|emei|tibet|cmount|flags|yak|lhasa|danxia|forbb8|pagoda17|snl|gwall|camel|dunhuang12|crack|horse|snow|ice|hill|forbb3|zhangjiajie|hua'),
 ('forest',r'panda|redp|bamb|deer|sparrow|crane|loc|teap|village|terr|taichi|monkey|giraffe|dali|silkw|playg|cdrone1(2|5)|aerial9|toh(4|21)|yangshuo|sichuan(7|10|12|17)|chengdu(11|23|24)'),
 ('food',r'food|dump|hotpot|wuhan(8|15)$|tea\d'),
 ('crowd',r'forb|beijing|toh|xian|hanfu|market|wuhan|lantern|dragon|cny|opera|dress|chengdu|sichuan|hutong|pingyao|gwall(1[5-9]|2[0-2])|china|temple|dalib'),
 ('home',r'baby|granny'),
 ('city',r'.')]
BED=dict(train=[('metro',.6)],sea=[('waves',.8),('wind_soft',.2)],night=[('wind_soft',.3)],space=[('wind_soft',.3)],rain=[('rain',.8)],fire=[('fire',.5)],
 mach=[('city_hum',.5)],works=[('city_hum',.8),('wind_soft',.3)],fw=[('fireworks',.8)],river=[('river',.5),('forest_day',.3)],cave=[('cave_room',.9)],pit=[('cave_room',.6),('crowd_murmur',.25)],
 mount=[('wind_soft',.9)],forest=[('forest_day',.8)],food=[('sizzle',.45),('crowd_murmur',.35)],crowd=[('crowd_murmur',.55)],home=[('cave_room',.4)],city=[('city_hum',.7)])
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
