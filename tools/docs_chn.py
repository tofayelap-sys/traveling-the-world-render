# docs_aus.py EP OUT : script, per-part SRT, YouTube metadata for the 7 China parts, from timeline.json + script.txt
import json,sys,os,textwrap
E,O=sys.argv[1:3]; os.makedirs(O+'/subtitles',exist_ok=True)
T=json.load(open(f'{E}/timeline.json')); txt={}
for l in open(f'{E}/script.txt'):
    p=l.rstrip('\n').split('|',2)
    if len(p)==3: txt[p[0]]=p[2]
CR=open(f'{E}/credits.txt').read().strip()
parts={}
for s in T['sections']: parts.setdefault(s['sec'][:2],[]).append(s)
PT={'P1':('The 8D City and the Impossible Skyline','8D CITY','A train drives through the middle of an apartment building, and the ground floor is a matter of opinion. Part 1 gets lost in Chongqing, the 8D city, then races through Shenzhen, Shanghai and the high-speed rail network that did not exist twenty years ago.'),
'P2':('The Great Wall and the Last Emperor','THE LAST ONE','The Great Wall was held together with sticky rice. The Forbidden City was built with a road made of ice. And the last emperor of China ended up pulling weeds for a living. Part 2 goes from the Wall to the palace, the Temple of Heaven and Tiananmen Square.'),
'P3':('The Tomb Nobody Dares to Open','DO NOT OPEN','Eight thousand soldiers guard a man who wanted to live forever. His tomb is still sealed. Part 3 meets the Terracotta Army, the first emperor, the accident that gave us gunpowder, the silk smugglers and the secret Library Cave of Dunhuang.'),
'P4':("Places That Don't Look Like Earth",'NOT EARTH','Striped mountains, stone towers in the mist, and a giant 233 feet tall, carved to calm a river. Part 4 travels through Zhangye Danxia, Guilin and the Li River, the Leshan Giant Buddha, Mount Emei, Dali and the high country of Tibet.'),
'P5':('Pandas and the War on Sparrows','ONE DOG: $20','The first live panda to reach America was taxed as a dog. And in 1958 a whole country went to war against a small brown bird, with terrible results. Part 5 meets giant pandas, red pandas, snow leopards and a deer that came back from extinction.'),
'P6':('The River That Made China','LOST FLEET','A dam so large that it slows the turning of the Earth. A dolphin that nobody has seen again. And a fleet that made Columbus look small. Part 6 follows the Yangtze through the Three Gorges, Wuhan, Nanjing and the water towns to Hangzhou.'),
'P7':('The Number That Worries China','THE NUMBER','Buildings without a fourth floor, the largest human migration on the planet, and one number that keeps the government awake. Part 7 goes from the Opium War and Hong Kong to dinner, dawn in the park, Lunar New Year and the future of China.')}
def ts(x,srt=False):
    x=max(0,x); h=int(x//3600); m=int(x%3600//60); s=x%60
    if srt:
        ms=int(round(x*1000)); return f'{ms//3600000:02d}:{ms%3600000//60000:02d}:{ms%60000//1000:02d},{ms%1000:03d}'
    return f'{h}:{m:02d}:{int(s):02d}' if h else f'{m}:{int(s):02d}'
REN=json.load(open(f'{E}/names.json'))
def nice(sec): return REN.get(sec) or sec.split(' ',1)[1].title().replace("'S","'s")
def srt(beats,a,fn):
    n=1;S=[]
    for b in beats:
        ch=[];cur=[]
        for w in txt[b['id']].split():
            cur.append(w)
            if len(' '.join(cur))>74 or (w[-1] in '.?!' and len(' '.join(cur))>30): ch.append(' '.join(cur));cur=[]
        if cur: ch.append(' '.join(cur))
        tot=sum(map(len,ch)); t=b['start']-a
        for c in ch:
            d=b['dur']*len(c)/tot; S+=[str(n),f'{ts(t,1)} --> {ts(t+d-.05,1)}','\n'.join(textwrap.wrap(c,42)),'']; n+=1; t+=d
    open(fn,'w').write('\n'.join(S))
TAGS=['china', 'china documentary', 'china 4k', 'china travel', 'chongqing', 'great wall of china', 'forbidden city', 'terracotta army', 'giant panda', 'shanghai', 'hong kong', 'xian', 'zhangye danxia', 'guilin', 'leshan giant buddha', 'three gorges dam', 'chinese history', 'last emperor', 'travel documentary', 'megastructures', 'china facts']
meta=[];L=['# CHINA: YouTube package, 7 parts','']
SC=['# CHINA: full English narration','']
for i,(k,ss) in enumerate(parts.items(),1):
    a=ss[0]['t0']; e=ss[-1]['t1']; sub,_,hook=PT[k]
    title=f'CHINA 4K | {sub} | Part {i} of 7'
    ch=[]
    for s in ss:
        t=s['t0']-a
        if ch and t-ch[-1][0]<15: continue
        ch.append((t,nice(s['sec'])))
    nxt=f'Next: Part {i+1}, {PT["P"+str(i+1)][0]}.' if i<7 else 'This is the final part. Start with Part 1 to see the whole journey.'
    desc=f'{hook}\n\nPart {i} of 7 of our China travel documentary in 4K. {nxt}\n\nCHAPTERS\n'+'\n'.join(f'{ts(t)} {n}' for t,n in ch)+f'\n\n#China #TravelDocumentary #4K\n\n{CR}'
    assert len(title)<=100 and len(desc.encode())<5000,(len(title),len(desc.encode()))
    meta.append(dict(part=i,title=title,description=desc,tags=TAGS,start=a,end=e))
    L+=[f'## Part {i}',f'**Title:** {title}','','```',desc,'```','']
    srt([b for b in T['beats'] if b['sec'][:2]==k],a,f'{O}/subtitles/China_Part{i}.srt')
    SC+=[f'## Part {i}: {sub} (length {ts(e-a)})','']
    for s in ss:
        SC+=[f'### {ts(s["t0"]-a)} [{ts(s["t0"])}] {nice(s["sec"])}','']+[txt[b['id']] for b in T['beats'] if b['sec']==s['sec']]+['']
L+=['## Tags',', '.join(TAGS)]
open(f'{O}/02_YOUTUBE_SEO.md','w').write('\n'.join(L)); open(f'{O}/01_FULL_SCRIPT.md','w').write('\n'.join(SC))
json.dump(meta,open(f'{E}/parts_meta.json','w'),indent=1,ensure_ascii=False)
srt(T['beats'],0,f'{O}/subtitles/China_Full.srt')
print([(m['part'],ts(m['end']-m['start']),len(m['title']),len(m['description'].encode())) for m in meta])
