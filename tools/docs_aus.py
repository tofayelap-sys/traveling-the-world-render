# docs_aus.py EP OUT : script, per-part SRT, YouTube metadata for the 7 Australia parts, from timeline.json + script.txt
import json,sys,os,textwrap
E,O=sys.argv[1:3]; os.makedirs(O+'/subtitles',exist_ok=True)
T=json.load(open(f'{E}/timeline.json')); txt={}
for l in open(f'{E}/script.txt'):
    p=l.rstrip('\n').split('|',2)
    if len(p)==3: txt[p[0]]=p[2]
CR=open(f'{E}/credits.txt').read().strip()
parts={}
for s in T['sections']: parts.setdefault(s['sec'][:2],[]).append(s)
PT={'P1':('The Emptiest Place on Earth','THE OUTBACK','Ninety miles of road without a single bend. A fence longer than the distance from New York to Los Angeles. And a space station that fell out of the sky. Part 1 crosses the Australian outback, where the nearest doctor arrives by plane and your neighbor may live a hundred miles away.'),
'P2':('Uluru and the Underground Town','ULURU','People steal small red rocks from here, and years later they mail them back. Part 2 goes to the red heart of Australia: Uluru, Kata Tjuta, wild camels, the truth about the Azaria Chamberlain case, and Coober Pedy, a town that lives under the desert.'),
'P3':('The Deadliest Animals in Australia','DEADLY','Crocodiles, funnel-web spiders, box jellyfish and the most venomous snake in the world. So which animal kills the most Australians? It is not on your list. Part 3 also meets the kangaroo, koala, platypus and cassowary, and one very famous animal that does not exist.'),
'P4':('Great Barrier Reef and the Lost Prime Minister','VANISHED','In 1967 the prime minister of Australia went for a swim and was never seen again. Part 4 dives into the Great Barrier Reef, the Whitsundays, K\'gari (Fraser Island) and the Daintree, a rainforest older than the Amazon.'),
'P5':('How Australia Lost a War to Birds','THEY LOST','In 1932 Australia sent soldiers with machine guns to fight emus. The emus won. Part 5 is the wild history of Australia: 65,000 years of the oldest living cultures on Earth, the convicts, the gold rush, Ned Kelly, the rabbits, the cane toads and the Great Emu War.'),
'P6':('Sydney, Melbourne and the Great Ocean Road','9, NOT 12','The man who designed the Sydney Opera House never saw it finished. There were never twelve Twelve Apostles. And Melbourne was almost called Batmania. Part 6 travels from Sydney, Bondi and the Gold Coast to the Blue Mountains, the Great Ocean Road and Tasmania.'),
'P7':('The Continent That Was in the Wrong Place','6 FEET OFF','A few years ago, Australia had to officially move itself on the map. Part 7 finds a pink lake, a 4.4-billion-year-old crystal, trains without drivers, the Black Summer fires, and the reason why Australian maps were six feet wrong.')}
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
TAGS=['australia','australia documentary','australia 4k','australia travel','outback','uluru','great barrier reef','sydney','melbourne','deadliest animals in australia','great emu war','coober pedy','great ocean road','tasmania','perth','kangaroo','saltwater crocodile','australian history','travel documentary','aboriginal culture','australia facts']
meta=[];L=['# AUSTRALIA: YouTube package, 7 parts','']
SC=['# AUSTRALIA: full English narration','']
for i,(k,ss) in enumerate(parts.items(),1):
    a=ss[0]['t0']; e=ss[-1]['t1']; sub,_,hook=PT[k]
    title=f'AUSTRALIA 4K | {sub} | Part {i} of 7'
    ch=[]
    for s in ss:
        t=s['t0']-a
        if ch and t-ch[-1][0]<15: continue
        ch.append((t,nice(s['sec'])))
    nxt=f'Next: Part {i+1}, {PT["P"+str(i+1)][0]}.' if i<7 else 'This is the final part. Start with Part 1 to see the whole journey.'
    desc=f'{hook}\n\nPart {i} of 7 of our Australia travel documentary in 4K. {nxt}\n\nCHAPTERS\n'+'\n'.join(f'{ts(t)} {n}' for t,n in ch)+f'\n\n#Australia #TravelDocumentary #4K\n\n{CR}'
    assert len(title)<=100 and len(desc.encode())<5000,(len(title),len(desc.encode()))
    meta.append(dict(part=i,title=title,description=desc,tags=TAGS,start=a,end=e))
    L+=[f'## Part {i}',f'**Title:** {title}','','```',desc,'```','']
    srt([b for b in T['beats'] if b['sec'][:2]==k],a,f'{O}/subtitles/Australia_Part{i}.srt')
    SC+=[f'## Part {i}: {sub} (length {ts(e-a)})','']
    for s in ss:
        SC+=[f'### {ts(s["t0"]-a)} [{ts(s["t0"])}] {nice(s["sec"])}','']+[txt[b['id']] for b in T['beats'] if b['sec']==s['sec']]+['']
L+=['## Tags',', '.join(TAGS)]
open(f'{O}/02_YOUTUBE_SEO.md','w').write('\n'.join(L)); open(f'{O}/01_FULL_SCRIPT.md','w').write('\n'.join(SC))
json.dump(meta,open(f'{E}/parts_meta.json','w'),indent=1,ensure_ascii=False)
srt(T['beats'],0,f'{O}/subtitles/Australia_Full.srt')
print([(m['part'],ts(m['end']-m['start']),len(m['title']),len(m['description'].encode())) for m in meta])
