# render.py EPDIR : renders EPDIR/edl.json shots to 3840x2160 25 fps segments, concatenates, muxes EPDIR/audio.m4a,
# writes out/<name>.mp4. Every shot is a real video clip (no stills).
import json,os,sys,subprocess,concurrent.futures as cf
E=sys.argv[1]; EDL=os.environ.get('EDL','edl.json'); J=json.load(open(f'{E}/{EDL}')); os.makedirs('seg',exist_ok=True); os.makedirs('out',exist_ok=True)
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
GRADE="eq=contrast=1.06:saturation=1.14:gamma=0.98,curves=r='0/0 0.5/0.51 1/1':b='0/0.02 0.5/0.5 1/0.97',unsharp=5:5:0.35"
def esc(t): return t.replace('\\','\\\\').replace(':','\\:').replace("'","\u2019").replace(',','\\,')
def one(i,s):
    out=f'seg/{i:04d}.mp4'
    if os.path.exists(out): return out
    d=s['dur']; mv=s.get('move','none')
    if mv=='pan_r': pre=f"scale=4032:2268:force_original_aspect_ratio=increase,crop=4032:2268,crop=3840:2160:x='(iw-ow)*t/{d}':y='(ih-oh)/2'"
    elif mv=='pan_l': pre=f"scale=4032:2268:force_original_aspect_ratio=increase,crop=4032:2268,crop=3840:2160:x='(iw-ow)*(1-t/{d})':y='(ih-oh)/2'"
    elif mv=='rise': pre=f"scale=4032:2268:force_original_aspect_ratio=increase,crop=4032:2268,crop=3840:2160:x='(iw-ow)/2':y='(ih-oh)*(1-t/{d})'"
    else: pre="scale=3840:2160:force_original_aspect_ratio=increase:out_color_matrix=bt709:out_range=tv,crop=3840:2160"+(f":(iw-ow)/2:(ih-oh)*{s['cy']}" if 'cy' in s else '')  # cy: where to cut a tall clip
    sp=float(s.get('speed',1)); vf=(f"setpts=PTS/{sp}," if sp!=1 else "")+f"fps=25,{pre},setsar=1,{GRADE},setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709"
    if s.get('fade_in'): vf+=f",fade=t=in:st=0:d={s['fade_in']}"
    if s.get('fade_out'): vf+=f",fade=t=out:st={d-s['fade_out']:.3f}:d={s['fade_out']}"
    for k,txt in enumerate(s.get('text',[])):  # [{"t":"GRINDELWALD","sub":"1,034 m","at":0.4}]
        a=txt.get('at',0.4); b=d-0.3
        al=f"if(lt(t,{a}),0,if(lt(t,{a+0.6}),(t-{a})/0.6,if(lt(t,{b-0.6}),1,max(0,({b}-t)/0.6))))"
        vf+=f",drawtext=fontfile={FONT}:text='{esc(txt['t'])}':fontsize={min(118,int(3300/(0.64*max(1,len(txt['t'])))))}:fontcolor=white:alpha='{al}':shadowcolor=black@0.6:shadowx=4:shadowy=4:x=170:y=h-430"
        if txt.get('sub'): vf+=f",drawtext=fontfile={FONT}:text='{esc(txt['sub'])}':fontsize=58:fontcolor=white@0.92:alpha='{al}':shadowcolor=black@0.6:shadowx=3:shadowy=3:x=176:y=h-290"
    if s.get('note'):
        vf+=f",drawtext=fontfile={FONT}:text='{esc(s['note'])}':fontsize=34:fontcolor=white@0.78:shadowcolor=black@0.7:shadowx=2:shadowy=2:x=w-tw-90:y=h-110"
    cmd=['ffmpeg','-v','error','-y','-ss',str(s['start']),'-t',str(round(d*sp+0.5,3)),'-i',s['url'],'-an','-vf',vf,'-t',str(d),'-r','25',
         '-c:v','libx264','-preset','fast','-crf','18','-maxrate',MAXR,'-bufsize',BUF,'-pix_fmt','yuv420p','-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-profile:v','high','-level','5.1',
         '-x264-params','keyint=50:min-keyint=25','-movflags','+faststart',out+'.tmp.mp4']
    for a in range(6):
        r=subprocess.run(cmd)
        if r.returncode==0:
            try: got=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',out+'.tmp.mp4'],capture_output=True,text=True).stdout.strip())
            except ValueError: got=0
            if got<d-0.08: print('SHORT',i,s['id'],round(got,2),'of',d,'retry',flush=True); import time; time.sleep(5+10*a); continue
            os.rename(out+'.tmp.mp4',out); print('ok',i,s['id'],d,round(got,2),flush=True); return out
    raise SystemExit(f'segment {i} failed {s}')
# keep the whole file under GitHub's 2 GiB asset limit, however long the chapter is
LONG=sum(x['dur'] for x in J['shots'])>770  # every shot starts with a full buffer: a big one pushes long videos over GitHub's 2 GB file limit
MAXR=os.environ.get('MAXRATE') or f"{min(24.0,2.0e9*8/sum(x['dur'] for x in J['shots'])/1e6/1.1-0.3-(1.5 if LONG else 0)):.1f}M"; BUF='20M' if LONG else '54M'; print('maxrate',MAXR,BUF)
# Wikimedia refuses many parallel range requests (429): fetch each Commons file once, slowly, then read it locally
import hashlib,time
os.makedirs('cache',exist_ok=True)
for u in sorted({x['url'] for x in J['shots'] if 'wikimedia.org' in x['url']}):
    f='cache/'+hashlib.md5(u.encode()).hexdigest()+os.path.splitext(u.split('?')[0])[1]
    for a in range(10):
        if os.path.exists(f) and os.path.getsize(f)>100000: break
        r=subprocess.run(['curl','-sSfL','--retry','3','-A','StockMediaFetcher/1.0','-o',f,u])
        if r.returncode==0: break
        time.sleep(30*(a+1))
    for x in J['shots']:
        if x['url']==u: x['url']=os.path.abspath(f)
    print('cached',u[:90],os.path.getsize(f) if os.path.exists(f) else 0,flush=True)
# fetch every remote clip whole and verify it decodes, so a dropped stream can't cut a shot short
def dur(f):
    try: return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout.strip())
    except ValueError: return 0
def fetch(u):
    f='cache/'+hashlib.md5(u.encode()).hexdigest()+'.mp4'
    for a in range(6):
        if os.path.exists(f+'.ok') and dur(f)>1: return u,f
        r=subprocess.run(['curl','-sSfL','--retry','5','--retry-all-errors','-A','StockMediaFetcher/1.0','-o',f,u])
        if r.returncode==0 and dur(f)>1: open(f+'.ok','w').close(); return u,f
        print('fetch retry',a,r.returncode,u,flush=True); time.sleep(5+5*a)
    print('FETCH FAILED',u,flush=True); return u,u
rem=sorted({x['url'] for x in J['shots'] if x['url'].startswith('http')})
with cf.ThreadPoolExecutor(6) as ex: got=dict(ex.map(fetch,rem))
for x in J['shots']:
    if x['url'] in got: x['url']=os.path.abspath(got[x['url']])
print('fetched',len(rem),flush=True)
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
