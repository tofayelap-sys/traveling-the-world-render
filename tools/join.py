# join.py EP MODE : after render.yml's matrix, joins chapter files from dl/ and uploads them to release EP-4k.
#  MODE single: out/<BASE>.mp4 from the *_lite chapters (< 2 GiB)
#  MODE parts : out/<BASE>_PartN.mp4 from the full-quality chapters, grouped into parts < 1.95 GiB
# Each output gets its slice of EP/audio_full.m4a, so there are no audio gaps at chapter joins.
import json,glob,os,subprocess,sys
E,MODE=sys.argv[1],sys.argv[2]; LIM=1.95*2**30
chs=sorted(glob.glob(f'{E}/edl_ch*.json'),key=lambda p:int(p.split('_ch')[-1][:-5]))
J=[json.load(open(p)) for p in chs]; base=J[0]['name'].rsplit('_ch',1)[0]
def join(files,a0,a1,out):
    open('list.txt','w').write(''.join(f"file '{os.path.abspath(f)}'\n" for f in files))
    subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','list.txt','-ss',str(a0),'-t',str(a1-a0),'-i',f'{E}/audio_full.m4a',
        '-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','256k','-shortest','-movflags','+faststart',out],check=True)
    sz=os.path.getsize(out); print(out,round(sz/2**30,3),'GiB',flush=True)
    if sz>=2**31-2**20: print('too big for a release asset, skipped'); os.remove(out); return
    subprocess.run(['gh','release','upload',f'{E}-4k',out,'--clobber'],check=True); os.remove(out)
os.makedirs('out',exist_ok=True)
if MODE=='single':
    join([f"dl/{j['name']}_lite.mp4" for j in J],J[0]['a0'],J[-1]['a1'],f'out/{base}.mp4')
else:
    groups=[[]]; sz=0
    for j in J:
        s=os.path.getsize(f"dl/{j['name']}.mp4")
        if groups[-1] and sz+s>LIM: groups.append([]); sz=0
        groups[-1].append(j); sz+=s
    for k,g in enumerate(groups,1):
        join([f"dl/{j['name']}.mp4" for j in g],g[0]['a0'],g[-1]['a1'],f'out/{base}_Part{k}of{len(groups)}.mp4')
