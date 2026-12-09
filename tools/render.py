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
    else: pre="scale=3840:2160:force_original_aspect_ratio=increase,crop=3840:2160"
    vf=f"fps=25,{pre},setsar=1,{GRADE}"
    if s.get('fade_in'): vf+=f",fade=t=in:st=0:d={s['fade_in']}"
    if s.get('fade_out'): vf+=f",fade=t=out:st={d-s['fade_out']:.3f}:d={s['fade_out']}"
    for k,txt in enumerate(s.get('text',[])):  # [{"t":"GRINDELWALD","sub":"1,034 m","at":0.4}]
        a=txt.get('at',0.4); b=d-0.3
        al=f"if(lt(t,{a}),0,if(lt(t,{a+0.6}),(t-{a})/0.6,if(lt(t,{b-0.6}),1,max(0,({b}-t)/0.6))))"
        vf+=f",drawtext=fontfile={FONT}:text='{esc(txt['t'])}':fontsize=118:fontcolor=white:alpha='{al}':shadowcolor=black@0.6:shadowx=4:shadowy=4:x=170:y=h-430"
        if txt.get('sub'): vf+=f",drawtext=fontfile={FONT}:text='{esc(txt['sub'])}':fontsize=58:fontcolor=white@0.92:alpha='{al}':shadowcolor=black@0.6:shadowx=3:shadowy=3:x=176:y=h-290"
    if s.get('note'):
        vf+=f",drawtext=fontfile={FONT}:text='{esc(s['note'])}':fontsize=34:fontcolor=white@0.78:shadowcolor=black@0.7:shadowx=2:shadowy=2:x=w-tw-90:y=h-110"
    cmd=['ffmpeg','-v','error','-y','-ss',str(s['start']),'-t',str(d+0.5),'-i',s['url'],'-an','-vf',vf,'-t',str(d),'-r','25',
         '-c:v','libx264','-preset','fast','-crf','18','-maxrate',os.environ.get('MAXRATE','27M'),'-bufsize','54M','-pix_fmt','yuv420p','-profile:v','high','-level','5.1',
         '-x264-params','keyint=50:min-keyint=25','-movflags','+faststart',out+'.tmp.mp4']
    for a in range(3):
        r=subprocess.run(cmd)
        if r.returncode==0: os.rename(out+'.tmp.mp4',out); print('ok',i,s['id'],d,flush=True); return out
    raise SystemExit(f'segment {i} failed {s}')
with cf.ThreadPoolExecutor(int(os.environ.get('JOBS','2'))) as ex: segs=list(ex.map(lambda a:one(*a),enumerate(J['shots'])))
open('seg/list.txt','w').write(''.join(f"file '{os.path.abspath(x)}'\n" for x in segs))
name=J['name']
AUD=f'{E}/audio.m4a'
if 'a0' in J:
    AUD='seg/aud.m4a'; subprocess.run(['ffmpeg','-v','error','-y','-ss',str(J['a0']),'-t',str(J['a1']-J['a0']),'-i',f'{E}/audio.m4a','-c:a','aac','-b:a','320k',AUD],check=True)
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','seg/list.txt','-i',AUD,'-map','0:v','-map','1:a','-c:v','copy','-c:a','copy','-shortest','-movflags','+faststart',f'out/{name}.mp4'],check=True)
subprocess.run(['ffprobe','-v','error','-show_entries','stream=codec_name,width,height,r_frame_rate:format=duration,size,bit_rate','-of','default=nw=1',f'out/{name}.mp4'])
# QC frames: one per 30 s
os.makedirs(f'{E}/qc',exist_ok=True)
subprocess.run(f"ffmpeg -v error -y -i out/{name}.mp4 -vf fps=1/20,scale=480:-2,tile=4x7 -frames:v 1 {E}/qc/contact_{name}.jpg",shell=True)
print('RENDER_DONE')
