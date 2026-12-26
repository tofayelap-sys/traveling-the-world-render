# split_chn.py : chn01 (one hour, 7 chapters) -> chn02 = six self-contained videos (chapter Pn = video n)
import json,re,os,shutil,collections
O={};SEC={}
for l in open('chn01/script.txt'):
    if l[0]=='P': a,s,t=l.rstrip('\n').split('|',2); O[a]=t; SEC[a]=s
N={ # id -> (text, card or None=keep, keys or None=keep)
'P401':("And the people in this city don't think it's strange at all. They walk out of a door on the twentieth floor, and call it the street. They eat dinner inside a bomb shelter. And once a year, hundreds of millions of people in this country try to go home at the same time.","","chongqing14 chongqing22 tunnel9 lantern2"),
'P402':("So here's the question. What is it like to live in a place where the impossible keeps turning into an ordinary Tuesday? Let's start with the city that will confuse you faster than any other on Earth.","","chongqing21 chongqing17 chongqing5"),
'P007':("This is Chongqing. Some people call it the eight-D city, because three dimensions don't seem to be enough.",None,None),
'P022':("But the size isn't the shocking part. The speed is. Look at this skyline, and guess how old it is.",None,None),
'P258':("That's why it sounds like this. Long ago, Chinese alchemists were looking for a medicine that would let people live forever, and they invented gunpowder by mistake. One night a year, that mistake lights up the entire sky.",None,None),
'P403':("So, could you live there? On the twentieth floor, or the first one, or whatever it is? Tell me in the comments. And there's another side of this country waiting for you, right here, on Traveling the World.","TELL ME IN THE COMMENTS / Could you live here?","chongqing20 chongqing4 chongqing2 chongqing1"),
'P411':("In December of 1908, a two-year-old boy was carried into this palace, screaming for his nurse. They put him on a throne, and told him that he was the ruler of the world. Fifty years later, in the same city, he was pulling weeds in a public garden.","","forb12 forb16 forb15 suzhou15"),
'P412':("For almost five hundred years, this was the most secret place in China. If you walked in here without permission, you could die for it. So how does an emperor lose all of this? It starts a long way from here, with a wall, and with one general who opened the gate.","","forb2 forbb1 forb5 gwall2"),
'P057':("And this is what they rode toward. The Forbidden City. From the outside, it's a wall and a gate. On the inside, it's almost a city of its own.",None,None),
'P066':("Which brings us back to that little boy. His name was Puyi. He was two years old, and he screamed for his nurse all the way through his own coronation.",None,None),
'P413':("So how do you lose an empire? Maybe it's never the wall that fails. The wall was fine. It's the gate, and the person who's standing next to it. And the last one who sat on that throne had to learn to tie his own shoes. And then he got up in the morning, and went to work, like everybody else.","","gwall6 gwall3 forb9 forb17 hangzhou16"),
'P414':("If you could walk through that gate, five hundred years ago, would you take the risk? Tell me in the comments. And the first emperor of China has an even stranger story than the last one. You'll find it here, on Traveling the World.","TELL ME IN THE COMMENTS / Would you walk through that gate?","forb11 china5 forb4 beijing1"),
'P421':("And that army is guarding somebody. He's less than a mile away, under a green hill. He's been there for twenty-two hundred years. Everybody knows exactly where he is. And nobody dares to open the door.","","army8 terracotta10 zhangjiajie6 army21"),
'P422':("So here's the question. What's under that hill, that scientists are so careful about? To answer that, you have to know who he was. He wanted the one thing that no emperor ever got. He wanted to never die. Let's meet his soldiers first.","","terracotta8 candle12 army26"),
'P423':("So that's the strange thing about this place. A man wanted to live forever, and it may have been the medicine that killed him. But here we are, twenty-two hundred years later, and we're still talking about him. So maybe, in a way, it worked.","","army5 terracotta21 terracotta4 army2"),
'P424':("Would you open that tomb? Or would you leave him alone? Tell me in the comments. And there's more of the old world waiting for you, right here, on Traveling the World.","TELL ME IN THE COMMENTS / Would you open the tomb?","army25 xian18 army19 xian10"),
'P431':("And it isn't the only place in China that looks like somebody made a mistake. There are mountains here that are made of sea creatures. There's a stone giant who was carved to calm a river, and it worked. And there's a shadow, with a rainbow around its head, that follows you across the clouds.","","yangshuo8 liriver4 sichuan16 emei9"),
'P432':("So here's the question. What does the Earth do, when it has millions of years, and nobody's watching? Let's go and see, from the desert to the roof of the world.","","danxia16 danxia2 tibet9"),
'P433':("So that's one country. Twenty-four million years, lying on its side. The bottom of an ocean, standing up. And a monk who wanted to calm a river, and never got to see that it worked. None of it looks real. And all of it is still there, tonight, when the light gets low.","","danxia14 yangshuo9 sichuan5 emei1"),
'P434':("Which one would you want to stand in front of? Tell me in the comments. And there's another corner of the world waiting for you, right here, on Traveling the World.","TELL ME IN THE COMMENTS / Which place would you choose?","danxia12 guilin2 tibet6 dali1"),
'P441':("But this isn't only a story about a funny bear. This is a country that went to war against a sparrow, and lost. There's a deer that went extinct here, and came back from an English lawn. And there's a river dolphin that scientists looked for, for six weeks.","","panda5 sparrow7 deer10 yang1"),
'P442':("So here's the question. What happens to an animal, when more than a billion people share its home? Sometimes, the answer is a miracle. And sometimes, it's two billion dead birds. Let's start with the lucky one.","","crane8 sparrow15 panda13"),
'P178':("And then, there's the war. This is the enemy. A tree sparrow. It weighs less than an ounce.",None,None),
'P204':("But not everybody gets that second chance. There was a white dolphin in the Yangtze River, called the baiji. People here called it the goddess of the Yangtze. It had lived in this river for millions of years. And then came the ships, and the fishing nets, and the dams.",None,None),
'P443':("So this country can wipe an animal out. And it can bring one back. The same people have done both. The sparrows are in the trees again. The deer are running wild. And somewhere in these mountains, a panda just rolled down a hill, for no reason at all.","","sparrow10 deer11 panda14 panda9"),
'P444':("If you could save only one of them, which one would it be? Tell me in the comments. And there's another story waiting for you, right here, on Traveling the World.","TELL ME IN THE COMMENTS / Which one would you save?","panda24 redp7 snl3 panda16"),
'P451':("On this river, there's a dam so heavy that it changed the spin of the whole planet. There's a city wall that's held together by sticky rice. There was a fleet of three hundred ships, that simply stopped. And in the hills behind it, a gardener in a wig pulled off what may be the greatest theft in history.","","gorge4 nanjing17 ship6 teap9"),
'P452':("So here's the question. How does one river build a country, and what does it take in return? Let's go down it, from the cliffs to the sea.","","gorge6 yang8 shanghai3"),
'P211':("The first Ming emperor put a wall around it, so big that a lot of it is still here. It took more than twenty years, and about two hundred thousand workers. And in the joints between the bricks, the builders used something you can eat. Sticky rice, cooked into the mortar.",None,None),
'P215':("It looks ancient, and it's younger than most of the people taking pictures of it. But the thing it was built for really is old. That happens a lot in this country.",None,None),
'P213':("Not everything here was made by nature. Just outside the city of Nanjing, you can walk into this. It looks like the inside of a dream. It's a Buddhist palace, built down into the pit of an abandoned iron mine.",None,None),
'P216':("But the best story in Nanjing isn't in the wall. It's down by the river, where the old shipyards used to be. In 1405, the largest fleet the world had ever seen gathered on this water.",None,None),
'P235':("But there was one more thing the British did, to get their silver back. And it's the reason that the last city in this story exists.","","qingdao3 hkwild5"),
'P237':("This is that city. There are more skyscrapers here than in New York. More than in Dubai. More than in any other city on the planet. And two hundred years ago, this was a few fishing villages on a rock.",None,None),
'P453':("So how does one river build a country? It carried the rice, and the tea, and the ships. And it took things back. Towns, and temples, and the men who pulled the ropes. And it's still going, right now, from the ice of Tibet to the lights of Shanghai.","","gorge1 yang7 zhu4 shsky5"),
'P454':("Where would you get off the boat? The gorges, the water towns, or the lake with the white snake? Tell me in the comments. And there's another river, and another country, waiting for you, right here, on Traveling the World.","TELL ME IN THE COMMENTS / Where would you get off the boat?","hangzhou2 zhu8 gorge8 hk1"),
}
def r(a,b): return [f'P{i:03d}' for i in range(a,b+1)]
EP=[[('HOOK',['P001','P002','P401','P402'])]+[r(7,18),r(246,249),r(19,34),r(250,263),('END',['P267','P268','P403'])],
 [('HOOK',['P411','P412'])]+[r(40,78),('END',['P413','P414'])],
 [('HOOK',['P081','P082','P083','P421','P422'])]+[r(84,121),('END',['P423','P424'])],
 [('HOOK',['P124','P125','P431','P432'])]+[r(126,145),r(213,215),r(146,155),('END',['P433','P434'])],
 [('HOOK',['P158','P159','P160','P441','P442'])]+[r(161,192),r(204,206),('END',['P443','P444'])],
 [('HOOK',['P195','P196','P451','P452'])]+[r(197,203),r(207,212),r(216,245),('END',['P453','P454'])]]
REN={'COLD OPEN':None}
out=[]
for n,e in enumerate(EP,1):
    for b in e:
        lab,ids=b if isinstance(b,tuple) else (None,b)
        for p in [i for i in ids if i!="P236"]:
            s=lab or SEC[p].split(' ',1)[1]
            if s=='COLD OPEN': s={'P040':'THREE MYTHS','P041':'THREE MYTHS','P042':'THREE MYTHS','P237':'HONG KONG','P238':'HONG KONG'}[p]
            if s=='WRONG TURN': s='TEA THIEF'
            if s=='HONG KONG' and int(p[1:])>=242: s='HANDOVER'
            out.append(f"{p}|P{n} {s}|{N[p][0] if p in N else O[p]}")
ids=[x.split('|')[0] for x in out]; assert len(ids)==len(set(ids))
os.makedirs('chn02/tts',exist_ok=True); open('chn02/script.txt','w').write('\n'.join(out)+'\n')
D={}
for p in ids:
    if p not in N: shutil.copy(f'chn01f/tts/{p}.wav',f'chn02/tts/{p}.wav'); D[p]=O[p]
J='chn02/tts/text.json'
if os.path.exists(J): D={**json.load(open(J)),**D}
json.dump(D,open(J,'w'),ensure_ascii=False)
# shots of the checked film -> keys per paragraph (by position in the section)
S=json.load(open('chn01/edl_all.json'))['shots']; T=json.load(open('chn01f/timeline.json')); ST={}
for s in S: ST.setdefault(s['sec'],[]).append(s)
K=collections.defaultdict(list)
for sec,ss in ST.items():
    a=ss[0]['t0']; L=ss[-1]['t0']+ss[-1]['dur']-a; bs=[b for b in T['beats'] if b['sec']==sec]
    if not bs: continue
    x=[x for x in T['sections'] if x['sec']==sec][0]; t0,Q=x['t0'],x['t1']-x['t0']
    for s in ss:
        m=t0+(s['t0']+s['dur']*.5-a)/L*Q; c=[b for b in bs if b['start']-.4<=m] or bs[:1]
        if s['id'].isdigit() or s['id'].startswith('px'): K[c[-1]['id']].append(s['key'])
C={}
for l in open('chn01/plan_table.txt'):
    a=l.rstrip('\n').split('|'); C[a[0]]=a[1]
seen=set(); rows=[]
X={k:v.split() for k,v in {
'1HOOK':'chongqing19 chongqing6','1CHONGQING':'yang9 village19 market14 monorail11 market1 monorail8 food12','1HONGYADONG':'liriver11 market11','1FOG':'yang13 yang11','1FOOD':'food2 food7 hotpot6 food5 food8 dump19 hotpot8 food9 sichuan3 food4 food24 dump4 food21',
'1HOW BIG':'beijing2 tianjin16 tianjin6 tianjin13','1SHENZHEN':'shenzhen12 shenzhen17 shenzhen4 shenzhen18 shenzhen23 shenzhen3 shenzhen19 shenzhen24 shenzhen15','1CEMENT':'tianjin15 nanjing16 chengdu6 beijing9','1SHANGHAI':'shanghai7 shsky3 shanghai2 shsky7 shanghai19 shsky11 shanghai15','1LUCKY NUMBERS':'chengdu22 shanghai13','1PARKS':'taichi20 taichi22','1NEW YEAR':'market12 lantern15 lantern8 dragon2 dragon19 lantern16 dragon5 dragon9 lantern7 lantern4','1THE NUMBER':'market10 chengdu4 beijing12 chengdu8 market20 chengdu5','1END':'market5 market6 market3',
'2HOOK':'beijing14 gwall17','2THREE MYTHS':'gwall10','2FORBIDDEN CITY':'gwall18','2LAST EMPEROR':'gwall20 suzhou10 gwall21 suzhou13','2TEMPLE OF HEAVEN':'beijing13 beijing20 beijing5','2END':'beijing22',
'3HOOK':'army4','3THE ARMY':'army1 army12 army20 army21 terracotta13','3WEAPONS':'army24','3FIRST EMPEROR':'terracotta5','3IMMORTALITY':'suzhou8','3XIAN':'xian11 xian5 xian1 hanfu11 xian6 hanfu15 hanfu13 xian16','3PAGODA':'xian17 xian12 xian2','3SILK':'hanfu17 hanfu14 hanfu3','3LIBRARY CAVE':'xian20','3END':'xian3 xian15 xian19 hanfu4',
'4HOOK':'danxia20 danxia22','4DANXIA':'danxia10 danxia19 danxia8 danxia18 danxia21 danxia15','4GUILIN':'liriver5 liriver3 guilin8 guilin3 guilin9 yangshuo2 guilin11 guilin14 guilin6 village17','4STONE GIANT':'yang5 sichuan1 sichuan10','4EMEI':'emei6 emei14 emei7 emei10','4THE PALACE IN THE MINE':'nanjing10 nanjing1 nanjing13 nanjing19','4DALI':'dali3 dali7 dali12 dalib5 dali9 dalib19 dalib10 dali5 dalib20 dalib13 dali13','4HIGH COUNTRY':'tibet4 lhasa14 tibet8 lhasa5 tibet5 tibet1 tibet2 tibet14','4END':'liriver7 dali11 yangshuo1 yangshuo5',
'5CHENGDU':'chengdu10 chengdu21 sichuan6 chengdu18 sichuan8 chengdu3 sichuan17','5PANDAS':'panda6','5SPARROW WAR':'village8 sparrow12 wuhan10 chengdu17','5THE FAMINE':'village14 village16 village18','5THE LOST DOLPHIN':'village9 nanjing3','5END':'sichuan12',
'6HOOK':'zhu21 zhu18','6WUHAN':'wuhan1 wuhan17 wuhan8 wuhan9 wuhan14','6NANJING':'nanjing18 nanjing4','6TREASURE FLEET':'suzhou7','6GRAND CANAL':'suzhou14 zhu1','6WATER TOWNS':'zhu22 zhu5 zhu6 zhu10 zhu12','6HANGZHOU':'hangzhou8 hangzhou9 hangzhou17 hangzhou21 hangzhou20 hangzhou10','6TEA THIEF':'teap21','6HONG KONG':'hk4','6HANDOVER':'hk20','6END':'zhu11 hangzhou5 hangzhou3 zhu19'}.items()}
def extra(p,s,k,txt):
    want=round((len(txt.split())*.43+1.25)/5.4); pool=X.get(s[1]+s.split(' ',1)[1],[])
    while len(k)<want and pool: k=k+[pool.pop(0)]
    return k
for x in out:
    p,s,tx=x.split('|',2); card=''
    if p in N and N[p][2]: card,k=N[p][1] or '',N[p][2].split()
    else: k=K[p]
    if s not in seen and not s.endswith((' HOOK',' END')): card=C.get(SEC.get(p,''),'') or card
    seen.add(s); k=extra(p,s,list(dict.fromkeys(k)),tx)
    if s.endswith('THREE MYTHS') and p=='P040': card='THE GREAT WALL / Three things everybody knows'
    rows.append(f"{p}|{card}|{' '.join(k)}")
open('chn02/plan_table.txt','w').write('\n'.join(rows)+'\n')
P=json.load(open('chn01/plan_misc.json')); cks=[[x.split('|')[0] for x in out if x.split('|')[1].startswith(f'P{n} ')] for n in range(1,7)]
FB={'P1':'chongqing2 chongqing20 chongqing3 chongqing15 chongqing24 shsky5 shsky6 cdrone16 shenzhen8 tianjin5 chongqing10','P2':'gwall4 gwall5 gwall8 gwall9 forb2 forb7 forb10 toh11 toh5 beijing4 gwall16 gwall1','P3':'huangshan3 huangshan12 star5 xian18 xian21 army3 army6 army13 army16 terracotta9 xian13 dunhuang12 xian9 army22','P4':'yangshuo6 yangshuo8 liriver13 dali4 danxia14 danxia12 danxia11 emei7 emei1 cmount4 tibet3 guilin7 huangshan3','P5':'bamb11 bamb20 panda3 panda17 panda19 bamb11 bamb5 deer6 sparrow6 emei4 panda22','P6':'gorge1 gorge13 yang10 zhu15 zhu2 suzhou5 hangzhou7 hk4 hk12 gorge14 nanjing8 suzhou1'}
json.dump(dict(name='CHINA_4K',gap=1.25,max_reuse=1,fade_in=.5,fallback=FB,notes=P['notes'],start=P.get('start',{}) if isinstance(P.get('start',{}),dict) else {},cy=P.get('cy',{}),n={},
 after={c[-1]:7 for c in cks[:-1]},part_end=[c[-1] for c in cks],part_start=[c[0] for c in cks]),open('chn02/plan_misc.json','w'),indent=1,ensure_ascii=False)
shutil.copy('chn01/candidates.txt','chn02/candidates.txt'); os.makedirs('chn02/probe',exist_ok=True); shutil.copy('chn01/probe/probe.tsv','chn02/probe/probe.tsv')
if not os.path.exists('chn02/amb'): os.symlink('../chn01/amb','chn02/amb')
M={}
for l in open('chn01f/sb_map.txt'):
    a,t,o=[x.strip() for x in l.split('|')]; M.setdefault(a.split(' ',1)[1],f'{t}|{o}')
M.pop('COLD OPEN',None)
M.update({'STONE GIANT':'reawakening|30','FOOD':'path-through-the-mountains|190','SHANGHAI':'within-our-nature|30','LUCKY NUMBERS':'simplicity|60','PARKS':'golden-hour|30','THREE MYTHS':'vanguard|30','STICKY RICE':'cirrus|30','THE NUMBER':'penumbra|15','TEMPLE OF HEAVEN':'white-dawn|30','GUNPOWDER':'inflection|30','SILK':'the-great-sea|45','DANXIA':'golden-hour|30','GUILIN':'cirrus|30','DALI':'jul|0','PANDAS':'effervescence|45','ONE DOG':'within-our-nature|60','SNOW LEOPARD':'white-dawn|30','THE DAM':'escape-velocity|45','WUHAN':'freedom|45','THE PALACE IN THE MINE':'utopia|15','WATER TOWNS':'golden-hour|60','TEA THIEF':'chronicle|45','OPIUM':'the-long-dark|60','HANDOVER':'sentinel|30','THE LOST DOLPHIN':'memories-of-stone|0'})
H={1:('titan|20','artemis|30'),2:('hyperion|60','moonlight|60'),3:('eyes-in-the-void|0','artemis|60'),4:('age-of-wonder|0','clear-skies|30'),5:('three-sheets-to-the-wind|15','discovery|60'),6:('the-rise|15','aphelion|75')}
sec=[];[sec.append(x.split('|')[1]) for x in out if x.split('|')[1] not in sec]; m=[]
for s in sec:
    n,k=int(s[1]),s.split(' ',1)[1]; 
    if n==2 and k=='THE NUMBER': continue
    v=H[n][0] if k=='HOOK' else H[n][1] if k=='END' else M.get(k)
    if v and not (m and m[-1].split('|')[1]==v.split('|')[0]): m.append(f'{s}|{v}')
open('chn02/sb_map.txt','w').write('\n'.join(m)+'\n')
# sound effects keep their section name
R={}
for s in sec: R.setdefault(s.split(' ',1)[1],s)
ol=[]
for l in open('chn01/sfx_table.txt'):
    a=l.rstrip('\n').split('|')
    if len(a)==5:
        k=a[0].split(' ',1)[1]; full=[s for s in sec if s.split(' ',1)[1]==k and not (k=='THE NUMBER' and (s[1]=='2')!=(a[0][1]=='2'))]
        if k!='COLD OPEN' and k!='WRONG TURN' and full: ol.append('|'.join([full[0]]+a[1:]))
for n,p in enumerate(['HOOK']*6,1): ol.append(f'P{n} HOOK|0.3|whoosh|0.6|2')
ol+=['P1 HOOK|monorail5|metro|1.1|6','P3 HOOK|8|shovel|0.7|4','P2 HOOK|0.5|gong|0.8|5','P5 HOOK|panda5|whoosh|0.4|2']
open('chn02/sfx_table.txt','w').write('\n'.join(ol)+'\n')
print(len(out),'lines',[len(c) for c in cks],sec)
