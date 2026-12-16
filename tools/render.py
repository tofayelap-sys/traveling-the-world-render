# render.py EPDIR : renders EPDIR/edl.json shots to 3840x2160 25 fps segments, concatenates, muxes EPDIR/audio.m4a,
# writes out/<name>.mp4. Every shot is a real video clip (no stills).
import json,os,sys,subprocess,threading,collections,concurrent.futures as cf
E=sys.argv[1]; EDL=os.environ.get('EDL','edl.json'); J=json.load(open(f'{E}/{EDL}')); os.makedirs('seg',exist_ok=True); os.makedirs('out',exist_ok=True)
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
GRADE="eq=contrast=1.06:saturation=1.14:gamma=0.98,curves=r='0/0 0.5/0.51 1/1':b='0/0.02 0.5/0.5 1/0.97',unsharp=5:5:0.35"

# Source clips are downloaded whole first (streaming over HTTP sometimes cut off mid-clip and left short segments).
os.makedirs('src',exist_ok=True)
USES=collections.Counter(s['url'] for s in J['shots']); LOCKS=collections.defaultdict(threading.Lock); GL=threading.Lock()
def probe_dur(f):
    r=subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True)
    try: return float(r.stdout.strip())
    except: return 0.0
def nframes(f):
    r=subprocess.run(['ffprobe','-v','error','-count_packets','-select_streams','v','-show_entries','stream=nb_read_packets','-of','csv=p=0',f],capture_output=True,text=True)
    try: return int(r.stdout.strip().split(',')[0])
    except: return 0
def fetch(url,need):
    loc='src/'+str(abs(hash(url)))+'.mp4'
    with LOCKS[url]:
        for a in range(6):
            if os.path.exists(loc) and probe_dur(loc)>=need-0.05: return loc
            r=subprocess.run(['curl','-sSLf','--retry','5','--retry-delay','3','--connect-timeout','30','-o',loc+'.part',url])
            if os.path.exists(loc+'.part'): os.replace(loc+'.part',loc)
            if r.returncode==0 and probe_dur(loc)>=need-8: return loc  # complete file; shot start is moved back below if it is short
        raise SystemExit(f'download failed {url} need {need} got {probe_dur(loc) if os.path.exists(loc) else 0}')
def release(url):
    with GL:
        USES[url]-=1
        if USES[url]<=0:
            loc='src/'+str(abs(hash(url)))+'.mp4'
            if os.path.exists(loc): os.remove(loc)
def esc(t): return t.replace('\\','\\\\').replace(':','\\:').replace("'","\u2019").replace(',','\\,')
def one(i,s):
    out=f'seg/{i:04d}.mp4'
    if os.path.exists(out): return out
    d=s['dur']; mv=s.get('move','none')
    if mv=='pan_r': pre=f"scale=4032:2268:force_original_aspect_ratio=increase,crop=4032:2268,crop=3840:2160:x='(iw-ow)*t/{d}':y='(ih-oh)/2'"
    elif mv=='pan_l': pre=f"scale=4032:2268:force_original_aspect_ratio=increase,crop=4032:2268,crop=3840:2160:x='(iw-ow)*(1-t/{d})':y='(ih-oh)/2'"
    elif mv=='rise': pre=f"scale=4032:2268:force_original_aspect_ratio=increase,crop=4032:2268,crop=3840:2160:x='(iw-ow)/2':y='(ih-oh)*(1-t/{d})'"
    else: pre="scale=3840:2160:force_original_aspect_ratio=increase,crop=3840:2160"
    vf=f"fps=25,{pre},setsar=1,{GRADE}"
    if s.get('fade_in'): vf+=f",fade=t=in:st=0:d={s['fade_in']}"
    if s.get('fade_out'): vf+=f",fade=t=out:st={d-s['fade_out']:.3f}:d={s['fade_out']}"
    for k,txt in enumerate(s.get('text',[])):  # [{"t":"GRINDELWALD","sub":"1,034 m","at":0.4}]
        a=txt.get('at',0.4); b=d-0.3
        al=f"if(lt(t,{a}),0,if(lt(t,{a+0.6}),(t-{a})/0.6,if(lt(t,{b-0.6}),1,max(0,({b}-t)/0.6))))"
        vf+=f",drawtext=fontfile={FONT}:text='{esc(txt['t'])}':fontsize={min(118,int(3300/(0.64*max(1,len(txt['t'])))))}:fontcolor=white:alpha='{al}':shadowcolor=black@0.6:shadowx=4:shadowy=4:x=170:y=h-430"
        if txt.get('sub'): vf+=f",drawtext=fontfile={FONT}:text='{esc(txt['sub'])}':fontsize=58:fontcolor=white@0.92:alpha='{al}':shadowcolor=black@0.6:shadowx=3:shadowy=3:x=176:y=h-290"
    if s.get('note'):
        vf+=f",drawtext=fontfile={FONT}:text='{esc(s['note'])}':fontsize=34:fontcolor=white@0.78:shadowcolor=black@0.7:shadowx=2:shadowy=2:x=w-tw-90:y=h-110"
    src=fetch(s['url'],s['start']+d); sd=probe_dur(src)
    if sd<s['start']+d: s=dict(s,start=max(0.0,round(sd-d-0.1,2))); print('start moved',i,s['id'],s['start'],flush=True)
    vf+=',tpad=stop_mode=clone:stop_duration=0.5'
    cmd=['ffmpeg','-v','error','-y','-ss',str(s['start']),'-t',str(d+0.5),'-i',src,'-an','-vf',vf,'-t',str(d),'-r','25',
         '-c:v','libx264','-preset','fast','-crf','18','-maxrate',os.environ.get('MAXRATE','27M'),'-bufsize','54M','-pix_fmt','yuv420p','-profile:v','high','-level','5.1',
         '-x264-params','keyint=50:min-keyint=25','-movflags','+faststart',out+'.tmp.mp4']
    for a in range(3):
        r=subprocess.run(cmd)
        nf=nframes(out+'.tmp.mp4') if r.returncode==0 else 0
        if nf>=round(d*25)-1: os.rename(out+'.tmp.mp4',out); release(s['url']); print('ok',i,s['id'],d,nf,flush=True); return out
        print('short segment',i,s['id'],nf,'of',round(d*25),'retry',flush=True)
    raise SystemExit(f'segment {i} failed {s}')
with cf.ThreadPoolExecutor(int(os.environ.get('JOBS','2'))) as ex: segs=list(ex.map(lambda a:one(*a),enumerate(J['shots'])))
open('seg/list.txt','w').write(''.join(f"file '{os.path.abspath(x)}'\n" for x in segs))
name=J['name']
AUD=f'{E}/audio.m4a'
if 'audio' in J: AUD=f"{E}/{J['audio']}"
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','seg/list.txt','-i',AUD,'-map','0:v','-map','1:a','-c:v','copy','-c:a','copy','-shortest','-movflags','+faststart',f'out/{name}.mp4'],check=True)
subprocess.run(['ffprobe','-v','error','-show_entries','stream=codec_name,width,height,r_frame_rate:format=duration,size,bit_rate','-of','default=nw=1',f'out/{name}.mp4'])
# QC frames: one per 30 s
os.makedirs(f'{E}/qc',exist_ok=True)
subprocess.run(f"ffmpeg -v error -y -i out/{name}.mp4 -vf fps=1/20,scale=480:-2,tile=4x7 -frames:v 1 {E}/qc/contact_{name}.jpg",shell=True)
print('RENDER_DONE')
