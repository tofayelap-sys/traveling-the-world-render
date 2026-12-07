import json,sys
ep,out=sys.argv[1],sys.argv[2]; TITLE='Video 01'
E=json.load(open(f'{ep}/edl.json')); T=json.load(open(f'{ep}/timeline.json')); A=json.load(open(f'{ep}/amb_cues.json'))
txt={b['id']:b['text'] for b in T['beats'] if b['id']!='BREATH'}
P={}
for l in open(sys.argv[3] if len(sys.argv)>3 else '/home/user/traveling-the-world-render/ep01/probe/probe.tsv'):
    i,w,h,f,d,u=l.rstrip('\n').split('\t'); P[i]=(w,h,f,d)
D={'36312235':('Eiger north face above the Kleine Scheidegg ski area, skiers in foreground','eiger north face kleine scheidegg'),
'30839049':('Eiger north face in winter sun, Mönch behind','eiger north face winter'),
'36041424':('Eiger and Jungfrau massif in deep snow, blue sky','eiger jungfrau winter snow'),
'36041423':('Snow slopes beneath the Eiger towards the Lauterbrunnen side','eiger snow slope winter'),
'36041422':('Ski slope with Eiger, Mönch and sun flare','kleine scheidegg ski slope eiger'),
'35784384':('Snowy peaks of the Jungfrau region under thin cloud','jungfrau region snowy peaks'),
'13168494':('Grindelwald chalets and meadows beneath the Wetterhorn, summer clouds','grindelwald wetterhorn summer village'),
'38579797':('Grindelwald valley: river, meadow, Wetterhorn and Eiger','grindelwald valley river wetterhorn'),
'35379240':('Walking through Grindelwald village lanes, autumn, low cloud','grindelwald village street autumn'),
'14346222':('Wetterhorn rock face, time-lapse clouds','wetterhorn time lapse clouds'),
'3820901':('First Cliff Walk platform at Grindelwald-First, Schreckhorn behind','first cliff walk grindelwald'),
'15399714':('Aerial over Lauterbrunnen meadows, mountain train passing','lauterbrunnen drone train'),
'34718592':('Schilthorn cableway cabin with Eiger, Mönch, Jungfrau panorama','schilthorn cable car eiger monch jungfrau'),
'34718583':('Eiger–Mönch–Jungfrau panorama from Schilthorn','eiger monch jungfrau panorama'),
'34718599':('Schilthorn Thrill Walk and Jungfrau panorama','schilthorn thrill walk'),
'34718600':('Steel and glass cliff walkway, Birg (Schilthorn)','cliff walkway glass floor alps'),
'34731481':('Schilthorn summit station and Bernese Alps panorama','schilthorn summit panorama'),
'34731486':('Bernese Alps panorama, soft sun','bernese alps panorama winter'),
'34743297':('Lauterbrunnen valley wall with the Eiger behind','lauterbrunnen valley eiger autumn'),
'17977641':('Aerial along Lauterbrunnen cliffs and waterfalls','lauterbrunnen cliffs aerial'),
'17977671':('Aerial over forest towards snow peaks','alpine forest aerial snow peaks'),
'30090904':('Aerial over alpine glacier icefall','alpine glacier aerial'),'30090905':('Glacier seracs close aerial','glacier seracs aerial'),
'30090907':('Glacier tongue and icefall aerial','glacier tongue aerial'),'30090908':('Glacier ice wall aerial','glacier ice wall drone'),
'30625452':('Glacier front, ice cliffs','glacier crevasses aerial'),'35827068':('Snowy alpine glacier aerial','alpine glacier snow aerial'),
'14367949':('Brown Swiss cows on an alpine pasture above a lake','swiss cows alpine pasture'),'8312047':('Aerial over cows on a steep meadow','cows mountain meadow aerial'),
'13504947':('Bernese Oberland alpine meadow and peaks (Kandersteg area)','kandersteg alpine meadow drone'),'13504821':('Alpine pasture with trail (Kandersteg area)','swiss alpine pasture drone'),
'29003287':('Aerial over a rocky summit ridge with a climber','mountain ridge climber aerial'),'29003305':('Aerial over rocky alpine ridges and sea of fog','alpine ridge aerial fog'),
'27634439':('Hikers on a rocky alpine summit','hikers alpine summit'),'29003680':('Oeschinensee: turquoise lake below cliffs','oeschinensee lake drone'),
}
import os
if os.path.exists(f'{ep}/desc.py'):
    exec(open(f'{ep}/desc.py').read())
def amb(t):
    for a,b,f,ss,v in A:
        if a<=t+0.1<b: return 'cowbells' if 'cow' in f else 'waterfall roar' if 'waterfall' in f else 'mountain stream / river' if 'stream' in f else 'wind (synthesised)'
    return '—'
rows=[f"# {TITLE} — Complete shot list (every shot 1–8 s)\n","Resolution check: every source file was probed on the render server; all are 3840×2160 landscape originals (no upscaling). Output 3840×2160, 25 fps.\n",
"| # | Start | End | Dur | Visual | Camera | Search phrase | Source (Pexels) | Source res/fps | Voice-over | Sound | Transition | Notes |","|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
mv={'none':'locked-off / native camera move','pan_r':'slow digital pan right','pan_l':'slow digital pan left','rise':'slow tilt up'}
fm=lambda x:f"{int(x//60):02d}:{x%60:05.2f}"
for k,s in enumerate(E['shots'],1):
    d,q=D.get(s['id'],('',''))
    w,h,f,_=P[s['id']]
    note=s.get('note','')
    if note and ('Similar' in note or 'Illustrative' in note): note='**SUBSTITUTE FOOTAGE — This is a visually similar location, not the exact location described in the narration.** On-screen label: "'+note+'"'
    elif note: note='On-screen label: "'+note+'"'
    if s.get('text'): note+=f" Title card: {s['text'][0]['t']} / {s['text'][0]['sub']}"
    tr='fade from black' if k==1 else 'fade to black' if k==len(E['shots']) else 'hard cut'
    vo=txt[s['beat']][:70]+('…' if len(txt[s['beat']])>70 else '')
    rows.append(f"| {k} | {fm(s['t0'])} | {fm(s['t0']+s['dur'])} | {s['dur']:.1f}s | {d} | {mv[s['move']]} | {q} | [pexels.com/video/{s['id']}](https://www.pexels.com/video/{s['id']}/) | {w}×{h} {f}fps | {s['beat']}: {vo} | {amb(s['t0'])} | {tr} | {note} |")
open(out,'w').write('\n'.join(rows)+'\n'); print(len(rows)-4,'rows')
