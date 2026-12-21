# commons_video.py EPDIR : search Wikimedia Commons videos for each line in EPDIR/commons_queries.txt
# keep files >= 3840 wide with CC0/PD/CC BY/CC BY-SA; write EPDIR/probe/commons.tsv and frame strips EPDIR/probe/c/<n>.jpg
import sys,os,json,urllib.request,urllib.parse,time,re,subprocess
E=sys.argv[1]; os.makedirs(f'{E}/probe/c',exist_ok=True)
UA={'User-Agent':'TravelingTheWorldRender/1.0 (documentary production; github.com/tofayelap-sys)'}
# dense frame sheets: EPDIR/frames.txt lines "name step_seconds url" -> EPDIR/probe/c/<name>.jpg
if os.path.exists(f'{E}/frames.txt'):
    for l in open(f'{E}/frames.txt'):
        a=l.split()
        if len(a)<3: continue
        n,st,u=a[:3]; f='/tmp/'+n
        r=subprocess.run(['curl','-sSfL','--retry','5','--retry-delay','20','-A',UA['User-Agent'],'-o',f,u]); print(n,r.returncode)
        subprocess.run(['ffprobe','-v','error','-show_entries','stream=codec_name,width,height,r_frame_rate:format=duration','-of','csv=p=0',f])
        subprocess.run(['ffmpeg','-v','error','-i',f,'-vf',f"fps=1/{st},scale=384:-2,drawtext=text='%{{pts}}':fontcolor=yellow:box=1:boxcolor=black:fontsize=22,tile=5x12",'-q:v','4','-y',f'{E}/probe/c/{n}_%d.jpg'])
def api(**p):
    p.update(format='json')
    for i in range(12):
        try:
            j=json.load(urllib.request.urlopen(urllib.request.Request('https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(p),headers=UA),timeout=60))
            if 'too-busy' in str(j.get('error',{}).get('code','')): print('busy, sleep 60'); time.sleep(60); continue
            time.sleep(2); return j
        except urllib.error.HTTPError as e:
            ra=int(e.headers.get('Retry-After','30')); print('HTTP',e.code,ra); time.sleep(ra+5)
    return {}
MINW=int(open(f'{E}/commons_minw').read()) if os.path.exists(f'{E}/commons_minw') else 3840
seen=set(); out=open(f'{E}/probe/commons.tsv','w'); n=0
for q in open(f'{E}/commons_queries.txt'):
    q=q.strip()
    if not q: continue
    r=api(action='query',generator='search',gsrnamespace=6,gsrsearch=q+' filetype:video',gsrlimit=50,prop='imageinfo',iiprop='url|size|extmetadata|mediatype')
    for pg in (r.get('query',{}).get('pages',{}) or {}).values():
        t=pg['title']
        if t in seen: continue
        seen.add(t); ii=pg['imageinfo'][0]; md=ii.get('extmetadata',{})
        w,h=ii.get('width',0),ii.get('height',0); lic=md.get('LicenseShortName',{}).get('value','')
        art=re.sub('<[^>]+>','',md.get('Artist',{}).get('value','')).strip().replace('\t',' ')[:80]
        okl=bool(re.search(r'cc0|public domain|cc by(-sa)? ?[234]',lic,re.I)) and not re.search(r'nc|nd',lic,re.I)
        print(q,'|',t,w,h,lic)
        if w<MINW or h<MINW*9//16 or w<h or not okl: continue
        n+=1; url=ii['url']; dur=ii.get('duration',0)
        fr=[]
        for i,p in enumerate((0.1,0.5,0.9)):
            subprocess.run(['ffmpeg','-v','error','-ss',str(round(float(dur or 30)*p,1)),'-i',url,'-frames:v','1','-vf','scale=384:-2','-y',f'/tmp/c{i}.jpg'])
            fr.append(f'/tmp/c{i}.jpg')
        subprocess.run(['convert',*fr,'+append','-gravity','NorthWest','-fill','yellow','-undercolor','black','-pointsize','20','-annotate','+4+4',f'C{n} {t[5:60]} {int(float(dur or 0))}s',f'{E}/probe/c/C{n:03d}.jpg'])
        out.write('\t'.join(map(str,[f'C{n:03d}',t,w,h,dur,lic,art,url,ii['descriptionurl']]))+'\n'); out.flush()
subprocess.run('ls '+E+'/probe/c/*.jpg | sort > /tmp/cl; split -l 8 -d /tmp/cl /tmp/cp_; for p in /tmp/cp_*; do convert $(cat $p) -append -quality 80 '+E+'/probe/csheet_${p##*_}.jpg; done',shell=True)
print('COMMONS_DONE',n)
