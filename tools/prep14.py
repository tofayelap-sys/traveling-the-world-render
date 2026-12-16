# prep14.py EP DOCDIR ASSETDIRS... : timeline.json (VO placement per shot), amb_cues.json (per-shot SFX), music_cues.json (per-minute moods)
# for tools/mix_long.py. Needs EP/shots.json, EP/script.txt (P lines), EP/tts/Pnnn.wav, the script .md files in DOCDIR (for **BGM:** lines),
# and audio assets (slug.* files) in the given dirs (later dirs win).
import json,sys,re,os,glob,random,subprocess
import soundfile as sf
E,DOC=sys.argv[1],sys.argv[2]; random.seed(7)
A={}
for d in sys.argv[3:]:
    for f in glob.glob(d+'/*'):
        if f.endswith('.tsv'): continue
        A[os.path.splitext(os.path.basename(f))[0]]=os.path.abspath(f)
S=json.load(open(f'{E}/shots.json')); T0=[];t=0
for s in S: T0.append(t); t+=s['dur']
TOTAL=t
# ---- VO placement
lines=[l.rstrip('\n').split('|',2) for l in open(f'{E}/script.txt') if l.startswith('P')]
beats=[]; prev_end=0; drift=0
for pid,k,txt in lines:
    i=int(pid[1:]); d=sf.info(f'{E}/tts/{pid}.wav').duration
    st=max(T0[i]+0.25,prev_end+0.2)
    beats.append({'id':pid,'start':round(st,3),'dur':round(d,3),'shot':i}); prev_end=st+d
    if st+d>T0[i]+S[i]['dur']+3: drift+=1
json.dump({'total':TOTAL,'beats':beats},open(f'{E}/timeline.json','w'),indent=0)
print('VO lines',len(beats),'late>3s',drift,'end',round(prev_end,1),'of',TOTAL)
# ---- per-shot SFX
MAP=[(r'jaguar|growl|big cat','jaguar jaguar2'),(r'thunder|storm','thunder'),(r'\brain\b|drips?|drops|downpour','rain'),
 (r'waterfall','waterfall'),(r'rapids|roaring water|tidal|bore|wave','rapids river'),(r'underwater|bubbl','underwater'),
 (r'splash|plop|jump','splash'),(r'river|stream|flow|lapping|trickle|water','river'),(r'paddl','paddle splash'),
 (r'footstep|boots|steps|walking','footsteps_leaves'),(r'macaw','macaw'),(r'parrot','parrots'),(r'toucan','toucan'),
 (r'howler','howler'),(r'capuchin','capuchin monkey'),(r'monkey','monkey howler'),(r'hoatzin','hoatzin parrots'),
 (r'oropendola','oropendola'),(r'piha','piha'),(r'eagle|harpy|hawk|raptor','eagle hawk'),(r'kingfisher','kingfisher'),
 (r'dawn|birdsong|birds?\b|chorus','dawn_chorus forest_birds'),(r'tree ?frog','frog_tree frogs'),(r'frog|toad','frogs frogs_night'),
 (r'cicada|insect|katydid','cicadas'),(r'cricket|night','crickets frogs_night'),(r'fire|crackl|ember|torch|candle|burn','fire'),
 (r'chainsaw|logging','chainsaw'),(r'engine|motor|outboard|hull','boat_engine outboard'),(r'plane|prop\b|aircraft','plane'),
 (r'helicopter|rotor','helicopter'),(r'wind|breeze|gust','wind'),(r'mosquito','mosquito'),(r'flies|buzz|swarm|bee','fly_swarm bees'),
 (r'\bbats?\b','bats'),(r'clock|tick','clock'),(r'camera|shutter','camera'),(r'typewriter|pencil|paper|page','typewriter page pencil'),
 (r'whoosh|swoosh','whoosh'),(r'boom|impact|thud|\bhit\b','impact'),(r'sting|tension|swell','sting'),
 (r'scan|beep|ping|data|sonar','ping'),(r'electric|zap|volt|crackle of','zap'),(r'drone tone|low tone|rumble','drone'),
 (r'crowd|voices|laughter|market|people','crowd'),(r'dig|soil|shovel|trowel|dirt|crumble','shovel'),(r'machete|chop','machete'),
 (r'cattle|\bcows?\b|moo','cattle'),(r'caiman|crocodile','caiman splash'),(r'branch|twig|snap','branch'),(r'creak','wood_creak'),
 (r'wings?|flap','wings'),(r'steam|hiss|boil','steam river'),(r'compass','clock'),(r'canopy|forest|jungle','dawn_chorus cicadas')]
MRX=[(re.compile(r,re.I),v.split()) for r,v in MAP]
amb=[]; missing={}
for i,s in enumerate(S):
    picks=[]
    for rx,slugs in MRX:
        if rx.search(s['sfx']):
            got=[x for x in slugs if x in A]
            if got: picks.append(got[0])
            else: missing[slugs[0]]=missing.get(slugs[0],0)+1
        if len(picks)>=3: break
    picks=list(dict.fromkeys(picks))
    for j,p in enumerate(picks):
        vol=1.3 if j==0 else 0.7
        if p in ('impact','sting','zap','whoosh','ping','jaguar','jaguar2','splash','camera','branch'): vol*=1.6
        amb.append([round(T0[i],3),round(T0[i]+s['dur'],3),A[p],round(random.uniform(0,40),1),round(vol,2)])
json.dump(amb,open(f'{E}/amb_cues.json','w'))
print('sfx cues',len(amb),'missing slugs',sorted(missing.items(),key=lambda x:-x[1])[:25])
# ---- music
TRK={'1':['aase','moonlight','bald_mountain'],'2':['aquarium','la_mer','moonlight'],'3':['bald_mountain','dvorak9_finale','beethoven5','danse_macabre','mountain_king'],
     '4':['vltava','dvorak_largo','grieg_morning','la_mer'],'5':['anitra','elephant','fossils']}
TRK={k:[x for x in v if x in A] for k,v in TRK.items()}
for k in TRK:
    if not TRK[k]: TRK[k]=TRK['4'] if k!='1' else ['drone']
bgm={}
for f in sorted(glob.glob(f'{DOC}/[01][0-9]_*.md')):
    cur=None
    for l in open(f):
        m=re.match(r'#+ .*?MINUTE (\d+)',l,re.I) or re.match(r'#+ .*?\b(\d\d):00\s*[–-]',l)
        if m: cur=int(m.group(1))
        if l.startswith('**BGM:**') and cur is not None: bgm[cur]=l
ev=[]  # (time, mood)
hits=[]
for mnt in range(90):
    l=bgm.get(mnt,'**BGM:** M4'); first=True
    for m in re.finditer(r'M([1-5])',l):
        ctx=l[m.end():m.end()+60]; tm=re.search(r'(\d{1,2}):(\d\d)',ctx)
        at=int(tm.group(1))*60+int(tm.group(2)) if tm and abs(int(tm.group(1))-mnt)<=1 else None
        if m.group(1)=='3' and re.match(r'\W*(hard )?(hit|boom|swell)',ctx,re.I):
            hits.append(at if at is not None else mnt*60+57); continue
        if first: ev.append((mnt*60,m.group(1))); first=False
        elif at is not None: ev.append((at,m.group(1)))
    if first: ev.append((mnt*60,'4'))
ev=sorted(set(ev)); seg=[]
for j,(a,md) in enumerate(ev):
    b=ev[j+1][0] if j+1<len(ev) else TOTAL
    if b<=a: continue
    if seg and seg[-1][2]==md: seg[-1][1]=b; continue
    seg.append([a,b,md])
# M5 funny pieces are short: cap at 14 s, then return to previous mood
seg2=[]
for a,b,md in seg:
    if md=='5' and b-a>14 and seg2: seg2+= [[a,a+14,'5'],[a+14,b,seg2[-1][2]]]
    else: seg2.append([a,b,md])
use={k:0 for k in TRK}; head={}; cues=[]
for a,b,md in seg2:
    tr=TRK[md][use[md]%len(TRK[md])]; use[md]+=1; f=A[tr]
    if f not in head: head[f]=random.uniform(5,40)
    dur=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout or 600)
    ss=head[f]%max(30,dur-30); head[f]=ss+(b-a)+5
    cues.append([a,b,f,round(ss,1)])
json.dump(cues,open(f'{E}/music_cues.json','w'))
for h in hits:
    if 'impact' in A: amb.append([h,h+2.4,A['impact'],0,2.6])
json.dump(amb,open(f'{E}/amb_cues.json','w'))
print('music segments',len(cues),'hits',len(hits),{k:sum(1 for c in seg2 if c[2]==k) for k in '12345'})
