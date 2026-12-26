# fix_sync.py EP FULLDIR IN.mp4 OUT.mp4 [gain dB] : rendered chapters are a few frames shorter than planned, which adds up over a
# full film. Finds each chapter's real length on the release, cuts the sound to it, and remuxes (video copied).
import json,subprocess,sys,re
E,D,I,O=sys.argv[1:5]; G=sys.argv[5] if len(sys.argv)>5 else '10.2'
R='repos/tofayelap-sys/traveling-the-world-render'; F=json.load(open(f'{D}/full.json'))
sh=lambda c: subprocess.run(c,shell=True,capture_output=True,text=True,check=True).stdout.strip()
A={a['name']:a['id'] for a in json.loads(sh(f"gh api {R}/releases/tags/{F['tag']}"))['assets']}
n=[]
for s in F['segs']:
    u=sh(f"curl -sS -o /dev/null -w '%{{redirect_url}}' -H \"Authorization: Bearer $(gh auth token)\" -H 'Accept: application/octet-stream' https://api.github.com/{R}/releases/assets/{A[s['file']]}")
    k=int(sh(f"ffprobe -v error -select_streams v:0 -show_entries stream=nb_frames -of csv=p=0 '{u}'").strip(','))
    n.append(min(k,s['f1'])-s['f0'])
tot=int(sh(f"ffprobe -v error -select_streams v:0 -show_entries stream=nb_frames -of csv=p=0 {I}").strip(','))
print('frames',n,sum(n),'film',tot,'planned',[s['f1']-s['f0'] for s in F['segs']]); assert abs(sum(n)-tot)<=2
fc=''
for i,s in enumerate(F['segs']):
    a0=json.load(open(f"{E}/edl_ch{s['ch']}.json"))['a0']+s['f0']/25; d=n[i]/25
    fc+=f"[0:a]atrim=start={a0}:end={a0+d},asetpts=PTS-STARTPTS,apad=whole_dur={d},atrim=duration={d}[a{i}];"
fc+=''.join(f'[a{i}]' for i in range(len(n)))+f'concat=n={len(n)}:v=0:a=1,volume={G}dB,alimiter=limit=0.84:attack=5:release=80:level=false[o]'
sh(f"ffmpeg -v error -y -i {E}/audio_mix.wav -filter_complex '{fc}' -map '[o]' -ar 48000 -c:a aac -b:a 192k {D}/audio_sync.m4a")
sh(f"ffmpeg -v error -y -i {I} -i {D}/audio_sync.m4a -map 0:v:0 -map 1:a:0 -c copy -movflags +faststart {O}")
print(sh(f"ffprobe -v error -show_entries stream=duration:format=size -of csv=p=0 {O}"))
