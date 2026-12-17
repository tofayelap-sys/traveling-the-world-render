# doc14.py EP OUTDIR : 05_Scene_Plan.md (every beat + its shots, links, music, sfx, text) and 09_Credits_and_Licences.md
import json,sys,os,collections
E,O=sys.argv[1],sys.argv[2]
T=json.load(open(f'{E}/timeline.json')); EDL=json.load(open(f'{E}/edl_all.json'))
AMB=json.load(open(f'{E}/amb_cues.json')); MUS=json.load(open(f'{E}/music_cues.json'))
CARDS=json.load(open(f'{E}/cards.json'))
CM={}
for l in open(f'{E}/probe/commons.tsv'):
    x=l.rstrip('\n').split('\t'); CM[x[0]]=x
def tc(t): t=int(t); return f'{t//3600:01d}:{t%3600//60:02d}:{t%60:02d}'
def link(i): return CM[i][8] if i in CM else f'https://www.pexels.com/video/{i}/'
def lic(path):
    d=os.path.dirname(path); b=os.path.splitext(os.path.basename(path))[0]
    for l in open(f'{d}/licences.tsv'):
        x=l.rstrip('\n').split('\t')
        if x[0]==b: return x
    return [b,'?','?','?']
txt={b['id']:b for b in T['beats'] if b['id']!='BREATH'}
by=collections.defaultdict(list)
for s in EDL['shots']: by[s['beat']].append(s)
def music_at(t):
    for a,b,f,ss in MUS:
        if a<=t<b: return os.path.splitext(os.path.basename(f))[0]
    return '-'
def amb_at(a,b):
    return sorted({os.path.splitext(os.path.basename(f))[0] for fs,fe,f,ss,v in AMB if fs<b and fe>a})
L=['# 05 Scene Plan — Türkiye: 12,000 Years Beneath the Surface (4K)','',
 f'Runtime {tc(EDL["total"])} · {len(EDL["shots"])} shots · {len(set(s["id"] for s in EDL["shots"]))} different clips · no clip window is used twice.','',
 'Voice (all scenes): warm, soft, deep male narrator, American/neutral English, unhurried, natural pauses (Kokoro am_michael, speed 0.92).',
 'Grade: cinematic warm grade on every shot. Camera: the move is in the source clip; slow-motion (0.6× or 0.85×) where the source is 50/60 fps or 30 fps.',
 'Transition: hard cuts inside a section; 3 s music crossfade and title card at each new section. "Illustrative footage — not the actual site" is burned in on every stand-in shot.','']
sec=None; n=0
for b in T['beats']:
    if b['id']=='BREATH': continue
    if b['sec']!=sec:
        sec=b['sec']; t,sub=CARDS.get(sec,['COLD OPEN','The tunnels beneath Hagia Sophia'])
        L+=['',f'## {sec} — {t}',f'*{sub}* · music: **{music_at(b["start"]+1)}**','']
    sh=by.get(b['id'],[])
    a=sh[0]['t0'] if sh else b['start']; e=sh[-1]['t0']+sh[-1]['dur'] if sh else b['start']+b['dur']
    L+=[f'### {b["id"]} · {tc(a)}–{tc(e)}','',f'> {b["text"]}','']
    L+=['| # | time | footage (direct link) | shows | speed | SFX / ambience | on-screen text |','|---|---|---|---|---|---|---|']
    for s in sh:
        n+=1; ons=[]
        if 'text' in s: ons.append(' / '.join(x['t']+(' — '+x['sub'] if x.get('sub') else '') for x in s['text']))
        if 'note' in s: ons.append(s['note'])
        L.append(f'| {n} | {tc(s["t0"])} ({s["dur"]:.1f}s) | [{s["id"]}]({link(s["id"])}) | {s["tag"]} | {s["speed"]} | {", ".join(amb_at(s["t0"],s["t0"]+s["dur"]))} | {"; ".join(ons)} |')
    L.append('')
open(f'{O}/05_Scene_Plan_and_Shotlist.md','w').write('\n'.join(L))
# credits
ids=sorted(set(s['id'] for s in EDL['shots']))
pex=[i for i in ids if i not in CM]; com=[i for i in ids if i in CM]
C=['# 09 Credits and Licences','','## Footage','',f'- {len(pex)} clips from **Pexels** (Pexels Licence: free for commercial use, attribution not required). Every clip ID and link is in 05_Scene_Plan_and_Shotlist.md.']
for i in com:
    x=CM[i]; C.append(f'- Wikimedia Commons: "{x[1].replace("File:","")}" by {x[6]} — {x[5]} — {x[8]}')
C+=['','## Music (public domain / CC0 recordings from Wikimedia Commons / Musopen)','']
seen=set()
for a,b,f,ss in MUS:
    if f in seen: continue
    seen.add(f); x=lic(f); C.append(f'- {x[1].replace("File:","")} — {x[2]}' + (f' — {x[3]}' if len(x)>3 and x[3] else '') + (f' — {x[5]}' if len(x)>5 and x[5] else ''))
C+=['','## Sound effects and ambience','']
seen=set()
for fs,fe,f,ss,v in AMB:
    if f in seen: continue
    seen.add(f); x=lic(f); C.append(f'- {x[0]}: {x[1].replace("File:","")} — {x[2]}' + (f' — {x[3]}' if len(x)>3 and x[3] else '') + (f' — {x[5]}' if len(x)>5 and x[5] else ''))
C+=['','## Narration','','- Kokoro TTS (Apache-2.0 model), voice am_michael.','',
 '## For the YouTube description (CC BY credits only)','']
cc=[CM[i] for i in com if 'BY' in CM[i][5].upper()]
for x in cc: C.append(f'Video: "{x[1].replace("File:","").rsplit(".",1)[0]}" by {x[6]} ({x[5]}, Wikimedia Commons)')
seen=set()
for fs,fe,f,ss,v in AMB:
    if f in seen: continue
    seen.add(f); x=lic(f)
    if 'BY' in x[2].upper(): C.append(f'Sound: "{x[1].replace("File:","").rsplit(".",1)[0]}" by {x[3]} ({x[2]}, Wikimedia Commons)')
C.append('Stock footage: Pexels.')
open(f'{O}/09_Credits_and_Licences.md','w').write('\n'.join(C)+'\n')
print('shots',n,'pexels',len(pex),'commons',len(com))
